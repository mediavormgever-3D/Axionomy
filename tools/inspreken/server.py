# SPDX-License-Identifier: GPL-3.0-or-later
"""De inspreeksite (D-60): een lokale website die elke opname meteen in de juiste lesmap zet.

Draait in een onzichtbare Blender (`Inspreken.bat`), want Blender kan Ogg Opus maken en lezen en
heeft numpy; er hoeft niets geïnstalleerd te worden. Alleen bereikbaar vanaf deze pc.

Stroom: pagina neemt op → POST /api/opname → ruwe opname naar opnames/ → verwerk.py →
opnames/<sleutel>.ogg → kopie in lessen/<hoofdstuk>/audio/ + index.<taal>.json. De lesmotor leest die
index (leerpad/engine/audio.py). Een zin is herkenbaar aan de hash van zijn tekst: verandert een
tekst, dan is dat een nieuwe zin; staat dezelfde zin in meer hoofdstukken, dan is één opname genoeg.
"""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
import urllib.parse
import wave
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import aud
import numpy as np

HIER = Path(__file__).resolve().parent
PROJECT = HIER.parents[1]
sys.path.insert(0, str(PROJECT))
sys.path.insert(0, str(HIER))

from leerpad.engine import lesloader, taal as taalmodule  # noqa: E402

import verwerk  # noqa: E402

OGG_BITRATE = 64000
SLEUTEL = re.compile(r"^[0-9a-f]{16}$")
EXTENSIES = {"audio/webm": ".webm", "audio/ogg": ".ogg", "audio/mp4": ".m4a", "audio/wav": ".wav", "audio/x-wav": ".wav"}
ZIN_BESTAND = re.compile(r"^[0-9a-f]{16}\.ogg$")
_SCHRIJVEN = threading.Lock()   # meerdere verbindingen tegelijk, maar één opname tegelijk verwerken


def _argumenten():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description="Inspreeksite van Blenama4D")
    p.add_argument("--poort", type=int, default=8765)
    p.add_argument("--opnames", type=Path, default=HIER / "opnames", help="map voor de ruwe opnames")
    p.add_argument("--lessen", type=Path, default=lesloader.LESSENMAP)
    p.add_argument("--geen-browser", action="store_true")
    return p.parse_args(argv)


ARG = _argumenten()
OPNAMES = ARG.opnames
LESSEN = ARG.lessen
REGISTER = OPNAMES / "register.json"


def sleutel_van(tekst):
    return hashlib.sha1(tekst.encode("utf-8")).hexdigest()[:16]


# --- de zinnen uit de lessen -----------------------------------------------------------------

def zinnen_uit(les):
    """[(tekst, stapnummer, rol, vorige, volgende)] in leesvolgorde, zoals de student ze hoort."""
    stappen = {}
    for nummer, stap in enumerate(les["stappen"], 1):
        stappen[stap["tekst"]] = nummer
        if stap.get("hint"):
            stappen[stap["hint"]["tekst"]] = nummer
    uit = []
    for naam, waarde in les["_teksten"].items():
        if isinstance(waarde, dict):
            delen = [("Uitleg", z) for z in waarde.get("waarom", [])] + [("Opdracht", z) for z in waarde.get("hoe", [])]
        else:
            rol = "Demo" if naam == "demo" else "Hint"
            delen = [(rol, z) for z in waarde]
        for i, (rol, zin) in enumerate(delen):
            uit.append((zin, stappen.get(naam), rol,
                        delen[i - 1][1] if i else None,
                        delen[i + 1][1] if i + 1 < len(delen) else None))
    return uit


def laad_register():
    try:
        return json.loads(REGISTER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def bewaar_register(register):
    OPNAMES.mkdir(parents=True, exist_ok=True)
    tijdelijk = REGISTER.with_suffix(".tmp")
    tijdelijk.write_text(json.dumps(register, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tijdelijk, REGISTER)


def met_verdiepingen(lessen):
    """Elk hoofdstuk, gevolgd door zijn verdiepingen (D-74)."""
    return [x for les in lessen for x in [les, *(les.get("_verdiepingen") or [])]]


def overzicht(taal="nl", van=None, tot=None):
    """Alle hoofdstukken en unieke zinnen in deze taal, met wat er al ingesproken is."""
    register = laad_register()
    hoofdstukken, zinnen = [], {}
    for les in met_verdiepingen(lesloader.laad_lessen(LESSEN, taal)):
        if (van is not None and les["nummer"] < van) or (tot is not None and les["nummer"] > tot):
            continue
        sleutels = []
        for zin, stap, rol, vorige, volgende in zinnen_uit(les):
            s = sleutel_van(zin)
            sleutels.append(s)
            item = zinnen.setdefault(s, {
                "sleutel": s, "tekst": zin, "plekken": [], "vorige": vorige, "volgende": volgende,
                "klaar": s in register, **{k: register.get(s, {}).get(k) for k in ("spreker", "duur", "waarschuwingen")},
            })
            item["plekken"].append({"les": les["id"], "nummer": les["nummer"], "titel": les["titel"], "stap": stap, "rol": rol})
        hoofdstukken.append({"id": les["id"], "nummer": les["nummer"], "titel": les["titel"],
                             "zinnen": list(dict.fromkeys(sleutels))})
    return {"taal": taal, "hoofdstukken": hoofdstukken, "zinnen": list(zinnen.values())}


# --- van opname naar lesmap ------------------------------------------------------------------

def _lees_audio(pad):
    geluid = aud.Sound(str(pad))
    return geluid.data(), int(geluid.specs[0])


def _schrijf_ogg(x, sr, doel):
    """Float → tijdelijke wav → Ogg Opus. Via aud, zodat er geen losse encoder nodig is."""
    with tempfile.TemporaryDirectory() as map_:
        wav = Path(map_) / "t.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())
        geluid = aud.Sound(str(wav))
        if sr != 48000:  # Opus kent geen 44,1 kHz
            geluid = geluid.resample(48000, aud.RESAMPLE_QUALITY_MEDIUM)
        tijdelijk = doel.with_suffix(".tmp.ogg")
        geluid.write(str(tijdelijk), 48000, aud.CHANNELS_MONO, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_OPUS,
                     OGG_BITRATE, 4096)
        del geluid
    os.replace(tijdelijk, doel)


def verwerk_opname(s, tekst, ruw_pad, spreker, taal="nl"):
    """Ruwe opname → register en lesmappen. Geeft het resultaat voor de pagina."""
    x, sr = _lees_audio(ruw_pad)
    uitkomst = verwerk.verwerk(x, sr, tekst)
    if uitkomst["audio"] is None:
        return {"ok": False, "waarschuwingen": uitkomst["waarschuwingen"]}
    _schrijf_ogg(uitkomst["audio"], sr, OPNAMES / f"{s}.ogg")
    register = laad_register()
    register[s] = {"tekst": tekst, "taal": taal, "spreker": spreker, "datum": time.strftime("%Y-%m-%d %H:%M"),
                   "ruw": ruw_pad.name, "duur": round(uitkomst["duur"], 2),
                   "stem_db": round(uitkomst["stem_db"], 1), "waarschuwingen": uitkomst["waarschuwingen"]}
    bewaar_register(register)
    synchroniseer()
    return {"ok": True, "duur": round(uitkomst["duur"], 2), "waarschuwingen": uitkomst["waarschuwingen"]}


def synchroniseer():
    """Zet elke lesmap gelijk aan het register: kopieën van opnames erin, verouderde eruit.

    Zo krijgt een nieuw hoofdstuk vanzelf de zinnen die al bestaan ("Klik op Verder."), en
    verdwijnt een opname uit de les zodra zijn tekst verandert. Ruwe opnames blijven altijd bewaard.
    """
    register = laad_register()
    per_taal = {taal: met_verdiepingen(lesloader.laad_lessen(LESSEN, taal)) for taal in taalmodule.TALEN}
    for i, nl in enumerate(per_taal["nl"]):
        map_ = nl["_map"] / "audio"
        indexen = {}
        for taal, lessen in per_taal.items():
            indexen[taal] = {}
            for zin, *_ in zinnen_uit(lessen[i]):
                s = sleutel_van(zin)
                if s in register and (OPNAMES / f"{s}.ogg").exists():
                    indexen[taal][zin] = f"{s}.ogg"
        nodig = {naam for index in indexen.values() for naam in index.values()}
        if not nodig and not map_.exists():
            continue
        map_.mkdir(exist_ok=True)
        for naam in nodig:
            bron, doel = OPNAMES / naam, map_ / naam
            if not doel.exists() or doel.stat().st_mtime < bron.stat().st_mtime:
                shutil.copy2(bron, doel)
        for bestand in map_.iterdir():  # alleen weg als geen enkele taal hem nog nodig heeft
            if ZIN_BESTAND.match(bestand.name) and bestand.name not in nodig:
                bestand.unlink()
        for taal, index in indexen.items():
            pad = map_ / f"index.{taal}.json"
            nieuw = json.dumps(index, ensure_ascii=False, indent=1)
            if not pad.exists() or pad.read_text(encoding="utf-8") != nieuw:
                pad.write_text(nieuw, encoding="utf-8")


def bewaar_ruw(s, data, soort):
    """De ruwe opname bewaren; de vorige blijft nog één keer staan, voor het geval dat."""
    OPNAMES.mkdir(parents=True, exist_ok=True)
    extensie = EXTENSIES.get(soort.split(";")[0].strip(), ".webm")
    for oud in OPNAMES.glob(f"{s}.ruw.*"):
        os.replace(oud, OPNAMES / f"{s}.vorige{oud.suffix}")
    pad = OPNAMES / f"{s}.ruw{extensie}"
    pad.write_bytes(data)
    return pad


def importeer(data):
    """Een zip van het meeneembestand: <sleutel>.<ext> plus meta.json met de spreker."""
    toegevoegd, overgeslagen, problemen = 0, 0, []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        try:
            meta = json.loads(z.read("meta.json").decode("utf-8"))
        except (KeyError, ValueError):
            meta = {}
        taal = meta.get("taal") if meta.get("taal") in taalmodule.TALEN else "nl"
        bekend = {z_["sleutel"]: z_["tekst"] for z_ in overzicht(taal)["zinnen"]}
        for naam in z.namelist():
            s, _, extensie = naam.partition(".")
            if not SLEUTEL.match(s) or f".{extensie}" not in EXTENSIES.values():
                continue
            if s not in bekend:  # de tekst is intussen veranderd
                overgeslagen += 1
                continue
            soort = next(k for k, v in EXTENSIES.items() if v == f".{extensie}")
            ruw = bewaar_ruw(s, z.read(naam), soort)
            uitkomst = verwerk_opname(s, bekend[s], ruw, meta.get("spreker") or "onbekend", taal)
            if uitkomst["ok"]:
                toegevoegd += 1
            else:
                problemen.append(bekend[s][:60])
    return {"ok": True, "toegevoegd": toegevoegd, "overgeslagen": overgeslagen, "problemen": problemen}


def meeneembestand(van, tot, taal="nl"):
    """De pagina als één los bestand, met de zinnen erin: te openen zonder server, op elke pc."""
    html = (HIER / "pagina.html").read_text(encoding="utf-8")
    data = overzicht(taal, van, tot)
    for z in data["zinnen"]:
        z.update(klaar=False, spreker=None, duur=None, waarschuwingen=None)
    ingebed = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return html.replace('<script id="meeneem-data" type="application/json"></script>',
                        f'<script id="meeneem-data" type="application/json">{ingebed}</script>').encode("utf-8")


# --- de website ------------------------------------------------------------------------------

def _taal(vraag):
    taal = vraag.get("taal", ["nl"])[0]
    return taal if taal in taalmodule.TALEN else "nl"


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *_):
        pass

    def _antwoord(self, data, soort="application/json; charset=utf-8", kop=None, status=200):
        if isinstance(data, (dict, list)):
            data = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", soort)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for naam, waarde in (kop or {}).items():
            self.send_header(naam, waarde)
        self.end_headers()
        self.wfile.write(data)

    def _eigen_site(self):
        """Alleen deze pagina mag schrijven, geen andere website die toevallig open staat."""
        host = self.headers.get("Host", "")
        oorsprong = self.headers.get("Origin")
        eigen = {f"localhost:{ARG.poort}", f"127.0.0.1:{ARG.poort}"}
        return host in eigen and (oorsprong is None or urllib.parse.urlparse(oorsprong).netloc in eigen)

    def do_GET(self):
        if not self._eigen_site():
            return self._antwoord({"ok": False}, status=403)
        url = urllib.parse.urlparse(self.path)
        vraag = urllib.parse.parse_qs(url.query)
        if url.path == "/":
            return self._antwoord((HIER / "pagina.html").read_bytes(), "text/html; charset=utf-8")
        if url.path == "/api/zinnen":
            return self._antwoord(overzicht(_taal(vraag)))
        if url.path.startswith("/audio/"):
            s = url.path[len("/audio/"):].removesuffix(".ogg")
            pad = OPNAMES / f"{s}.ogg"
            if SLEUTEL.match(s) and pad.exists():
                return self._antwoord(pad.read_bytes(), "audio/ogg")
            return self._antwoord({"ok": False}, status=404)
        if url.path == "/meeneem":
            van, tot = int(vraag.get("van", ["1"])[0]), int(vraag.get("tot", ["999"])[0])
            taal = _taal(vraag)
            return self._antwoord(meeneembestand(van, tot, taal), "text/html; charset=utf-8", {
                "Content-Disposition": f'attachment; filename="Blenama4D-inspreken-{taal}-H{van:02d}-H{tot:02d}.html"'})
        return self._antwoord({"ok": False}, status=404)

    def do_POST(self):
        if not self._eigen_site():
            return self._antwoord({"ok": False}, status=403)
        url = urllib.parse.urlparse(self.path)
        vraag = urllib.parse.parse_qs(url.query)
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        try:
            with _SCHRIJVEN:
                return self._schrijf(url, vraag, data)
        except Exception as fout:  # de spreker moet het zien; de opname zelf staat al op schijf
            return self._antwoord({"ok": False, "fout": str(fout)}, status=500)

    def _schrijf(self, url, vraag, data):
        if url.path == "/api/opname":
            s = vraag.get("sleutel", [""])[0]
            taal = _taal(vraag)
            bekend = {z["sleutel"]: z["tekst"] for z in overzicht(taal)["zinnen"]}
            if s not in bekend:
                return self._antwoord({"ok": False, "fout": "Deze zin bestaat niet meer. Laad de pagina opnieuw."}, status=409)
            ruw = bewaar_ruw(s, data, self.headers.get("Content-Type", "audio/webm"))
            return self._antwoord(verwerk_opname(s, bekend[s], ruw, vraag.get("spreker", [""])[0], taal))
        if url.path == "/api/import":
            return self._antwoord(importeer(data))
        return self._antwoord({"ok": False}, status=404)


def main():
    OPNAMES.mkdir(parents=True, exist_ok=True)
    synchroniseer()
    # Meerdere verbindingen: een browser houdt soms een lege verbinding open, en daar zou een
    # server die één ding tegelijk doet eeuwig op wachten (gemeten: "Opslaan..." bleef staan).
    try:
        server = ThreadingHTTPServer(("127.0.0.1", ARG.poort), Handler)
    except OSError:  # staat al aan: gewoon die openen
        print(f"De site draait al: http://localhost:{ARG.poort}/", flush=True)
        webbrowser.open(f"http://localhost:{ARG.poort}/")
        return
    server.daemon_threads = True
    adres = f"http://localhost:{ARG.poort}/"
    print(f"\nInspreken: {adres}\nLaat dit venster open zolang je inspreekt. Sluiten = stoppen.\n", flush=True)
    if not ARG.geen_browser:
        webbrowser.open(adres)
    server.serve_forever()


main()
