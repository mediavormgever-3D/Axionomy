# SPDX-License-Identifier: GPL-3.0-or-later
"""Feedback van testers, in het spel zelf (D-78). Alleen in een testversie.

Een tester klikt op Feedback, kiest wat voor opmerking het is en typt een zin. Hoofdstuk, stap,
de controle van de stap, de objecten in de scene en een schermafdruk gaan vanzelf mee. Met
Feedback versturen wordt alles één zip in Afbeeldingen\\Axionomy\\Feedback, om te mailen.
Er gaat niets via internet, en de voortgang van de student verandert niet.

Een testversie herken je aan `testversie.txt` in de pakketmap (de testzip, zie
tools/zip/maak_zip.py --test) of aan LEERPAD_TESTVERSIE=1.
"""

import json
import math
import os
import platform as _systeem
import re
import shutil
import time
import unicodedata
import zipfile
from datetime import datetime

from .. import NAAM, VERSIE
from .. import platform
from . import lesloader, predicaten, taal

MARKER = "testversie.txt"
SOORTEN = (("fout", "Iets werkt niet"), ("onduidelijk", "Onduidelijk"), ("idee", "Idee"), ("anders", "Anders"))
BEZIG = "_bezig.png"   # schermafdruk van het moment dat de tester op Feedback klikte
MAX_OBJECTEN = 60

_aantal = None         # opmerkingen die nog verstuurd moeten worden; None = nog niet geteld


def actief():
    if os.environ.get("LEERPAD_TESTVERSIE") == "1":
        return True
    return (lesloader.PAKKETMAP / MARKER).exists()


def map_():
    return platform.afbeeldingenmap() / "Feedback"


def _wachtmap():
    pad = map_() / "opmerkingen"
    pad.mkdir(parents=True, exist_ok=True)
    return pad


def bezig_pad():
    return _wachtmap() / BEZIG


def wachtend():
    """De opmerkingen die nog niet in een zip zitten, oudste eerst."""
    pad = map_() / "opmerkingen"
    if not pad.exists():
        return []
    return sorted(p for p in pad.glob("*.json"))


def aantal():
    global _aantal
    if _aantal is None:
        _aantal = len(wachtend())
    return _aantal


def _rond(waarden, cijfers=3):
    return [round(float(w), cijfers) for w in waarden]


def _objecten():
    import bpy
    scene = bpy.context.scene
    actief_ob = bpy.context.view_layer.objects.active
    uit = []
    for ob in list(scene.objects)[:MAX_OBJECTEN]:
        uit.append({
            "naam": ob.name,
            "soort": ob.type,
            "plek": _rond(ob.location),
            "rotatie_graden": [round(math.degrees(r), 1) for r in ob.rotation_euler],
            "schaal": _rond(ob.scale),
            "afmetingen": _rond(ob.dimensions),
            "geselecteerd": ob.select_get(),
            "actief": ob == actief_ob,
            "zichtbaar": ob.visible_get(),
        })
    return uit


def context(m):
    """Alles wat bij een opmerking hoort, behalve de opmerking zelf. Niets hiervan is nodig om te spelen."""
    import bpy
    les, stap = m.les, m.stap
    d = {
        "pakket": NAAM,
        "versie": VERSIE,
        "tijd": datetime.now().isoformat(timespec="seconds"),
        "naam": m.voortgang.get("naam") or "",
        "taal": taal.huidig(),
        "modus": m.modus,
        "blender": bpy.app.version_string,
        "systeem": _systeem.platform(),
        "venster": [w.width for w in bpy.context.window_manager.windows[:1]] + [w.height for w in bpy.context.window_manager.windows[:1]],
        "editmodus": bpy.context.mode,
    }
    if les:
        d["hoofdstuk"] = {"id": les.get("id"), "nummer": les.get("nummer"), "titel": les.get("titel")}
    if m.verdieping is not None:
        d["verdieping"] = les.get("id") if les else str(m.verdieping)
    if les and stap and m.modus in ("stap", "goed"):
        info = {
            "id": stap.get("id"),
            "nummer": m.stap_i + 1,
            "totaal": len(les["stappen"]),
            "soort": stap.get("soort", "stap"),
            "seconden_in_stap": round(time.monotonic() - m.stap_begin),
            "hint_getoond": bool(m.hint_getoond),
            "zinnen": lesloader.zinnen(les, stap["tekst"]),
            "klaar_als": stap.get("klaar_als"),
        }
        try:
            info["klaar_nu"] = bool(predicaten.evalueer(stap["klaar_als"], m.omg))
        except Exception as fout:  # de controle zelf mag een opmerking nooit tegenhouden
            info["klaar_nu"] = f"onbekend: {fout}"
        d["stap"] = info
    try:
        d["objecten"] = _objecten()
    except Exception as fout:
        d["objecten"] = f"onbekend: {fout}"
    return d


def maak_schermafdruk(window, pad):
    """Schermafdruk van het hele Blender-venster. Lukt het niet, dan gaat de opmerking toch door."""
    import bpy
    try:
        with bpy.context.temp_override(window=window, screen=window.screen):
            bpy.ops.screen.screenshot(filepath=str(pad), check_existing=False)
        return pad.exists()
    except Exception:
        return False


def _stempel(map_pad):
    basis = datetime.now().strftime("%Y%m%d-%H%M%S")
    stempel, i = basis, 1
    while (map_pad / f"{stempel}.json").exists():
        i += 1
        stempel = f"{basis}-{i}"
    return stempel


def bewaar(m, soort, tekst, schermafdruk=None):
    """Bewaar één opmerking. `schermafdruk` is een al gemaakte png (die wordt verplaatst)."""
    global _aantal
    wacht = _wachtmap()
    stempel = _stempel(wacht)
    data = context(m)
    data["soort"] = soort
    data["opmerking"] = (tekst or "").strip()
    if schermafdruk is not None and schermafdruk.exists() and schermafdruk.stat().st_size > 0:
        doel = wacht / f"{stempel}.png"
        shutil.move(str(schermafdruk), str(doel))
        data["schermafdruk"] = doel.name
    pad = wacht / f"{stempel}.json"
    tijdelijk = pad.with_suffix(".json.tmp")
    tijdelijk.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tijdelijk.replace(pad)
    _aantal = None
    return pad


def _veilig(tekst):
    """Een naam die in elke bestandsnaam past: 'Één Tester' wordt 'Een-Tester'."""
    tekst = unicodedata.normalize("NFKD", tekst or "").encode("ascii", "ignore").decode("ascii")
    tekst = re.sub(r"[^A-Za-z0-9]+", "-", tekst).strip("-")
    return tekst[:30] or "tester"


def _overzicht(rijen):
    regels = [f"{NAAM} {VERSIE}: feedback van een tester", "",
              "Elke opmerking is een .json met hoofdstuk, stap en scene, en meestal een .png ernaast.", ""]
    for r in rijen:
        h = r.get("hoofdstuk") or {}
        s = r.get("stap") or {}
        plek = f"H{h.get('nummer', 0):02d}" if h.get("nummer") is not None else "-"
        if s:
            plek += f" stap {s.get('nummer')} van {s.get('totaal')} ({s.get('id')})"
        regels.append(f"- {r.get('tijd', '')}  {plek}  [{r.get('soort')}]  {r.get('opmerking') or '(geen tekst)'}")
    return "\r\n".join(regels) + "\r\n"


def verstuur(naam=""):
    """Maak één zip van alle opmerkingen die nog wachten. Geeft het pad terug, of None als er niets is."""
    global _aantal
    lijst = wachtend()
    if not lijst:
        return None
    doelmap = map_()
    zipnaam = f"{NAAM}-feedback-{_veilig(naam)}-{datetime.now():%Y-%m-%d_%H%M%S}"
    zippad = doelmap / f"{zipnaam}.zip"
    rijen = []
    tijdelijk = zippad.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tijdelijk, "w", zipfile.ZIP_DEFLATED) as zf:
        for pad in lijst:
            data = json.loads(pad.read_text(encoding="utf-8"))
            rijen.append(data)
            zf.write(pad, pad.name)
            png = pad.with_suffix(".png")
            if png.exists():
                zf.write(png, png.name, compress_type=zipfile.ZIP_STORED)
        zf.writestr("overzicht.txt", _overzicht(rijen))
    tijdelijk.replace(zippad)
    # Wat in de zip zit, gaat naar verstuurd/: de volgende zip bevat alleen nieuwe opmerkingen.
    bewaard = doelmap / "verstuurd" / zipnaam
    bewaard.mkdir(parents=True, exist_ok=True)
    for pad in lijst:
        for deel in (pad, pad.with_suffix(".png")):
            if deel.exists():
                shutil.move(str(deel), str(bewaard / deel.name))
    _aantal = None
    return zippad


def open_map():
    pad = map_()
    pad.mkdir(parents=True, exist_ok=True)
    platform.open_map(pad)
