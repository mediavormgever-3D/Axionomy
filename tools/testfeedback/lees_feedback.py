# SPDX-License-Identifier: GPL-3.0-or-later
"""Zet de feedback-zips van testers om in één overzicht in Markdown (D-78).

    python tools/testfeedback/lees_feedback.py <zip of map met zips> [...] [--uit overzicht.md] [--png <map>]

Per opmerking: wie, wanneer, waar (hoofdstuk en stap), soort, de opmerking zelf, of de controle
van de stap op dat moment waar was, en welke schermafdruk erbij hoort. Met --png komen de
schermafdrukken in die map, met de naam van de zip ervoor. Leest alleen; verandert niets.
"""

import argparse
import json
import sys
import zipfile
from pathlib import Path


def zips(paden):
    for pad in paden:
        pad = Path(pad)
        if pad.is_dir():
            yield from sorted(pad.rglob("*.zip"))
        elif pad.suffix.lower() == ".zip":
            yield pad


def opmerkingen(zippad):
    with zipfile.ZipFile(zippad) as zf:
        for naam in sorted(n for n in zf.namelist() if n.endswith(".json")):
            data = json.loads(zf.read(naam).decode("utf-8"))
            data["_zip"] = zippad.name
            data["_bestand"] = naam
            yield data


def plek(d):
    h, s = d.get("hoofdstuk") or {}, d.get("stap") or {}
    tekst = f"H{h['nummer']:02d} {h.get('titel', '')}" if h.get("nummer") is not None else "-"
    if d.get("verdieping"):
        tekst += f" (verdieping {d['verdieping']})"
    if s:
        tekst += f", stap {s.get('nummer')}/{s.get('totaal')} `{s.get('id')}`"
    elif d.get("modus"):
        tekst += f", {d['modus']}"
    return tekst


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("paden", nargs="+")
    p.add_argument("--uit", type=Path)
    p.add_argument("--png", type=Path)
    args = p.parse_args()

    rijen = [d for z in zips(args.paden) for d in opmerkingen(z)]
    rijen.sort(key=lambda d: ((d.get("hoofdstuk") or {}).get("nummer") or 0, (d.get("stap") or {}).get("nummer") or 0, d.get("tijd", "")))
    regels = [f"# Feedback van testers ({len(rijen)} opmerkingen)", "",
              "| Waar | Soort | Opmerking | Controle waar? | Wie, versie, tijd | Schermafdruk |", "|---|---|---|---|---|---|"]
    for d in rijen:
        s = d.get("stap") or {}
        klaar = s.get("klaar_nu", "")
        opm = (d.get("opmerking") or "*(geen tekst)*").replace("|", "/").replace("\n", " ")
        png = d.get("schermafdruk") or ""
        regels.append(f"| {plek(d)} | {d.get('soort', '')} | {opm} | {klaar} | {d.get('naam') or '?'}, {d.get('versie', '?')}, {d.get('tijd', '')} | {png} |")
        if args.png and png:
            args.png.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(Path(next(z for z in zips(args.paden) if z.name == d["_zip"]))) as zf:
                (args.png / f"{Path(d['_zip']).stem}_{png}").write_bytes(zf.read(png))
    tekst = "\n".join(regels) + "\n"
    if args.uit:
        args.uit.write_text(tekst, encoding="utf-8")
        print(args.uit)
    else:
        sys.stdout.write(tekst)


if __name__ == "__main__":
    main()
