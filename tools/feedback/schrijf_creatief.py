# SPDX-License-Identifier: GPL-3.0-or-later
"""Zet tools/feedback/creatief_bron.yaml om naar creatief.yaml en de teksten van elk hoofdstuk.

    python -I -X utf8 tools/feedback/schrijf_creatief.py

Opnieuw draaien mag: het blok creatieve teksten aan het eind van teksten.*.yaml wordt vervangen.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "leerpad" / "vendor"))
import yaml  # noqa: E402

MERK = "# Creatieve opdracht (D-70)"


def regels(sleutel, waarde):
    uit = [f"{sleutel}:"]
    if isinstance(waarde, dict):
        for deel in ("waarom", "hoe"):
            uit.append(f"  {deel}:")
            uit += [f"    - {json.dumps(z, ensure_ascii=False)}" for z in waarde.get(deel, [])]
    else:
        uit += [f"  - {json.dumps(z, ensure_ascii=False)}" for z in waarde]
    return uit


def schrijf_teksten(pad, teksten):
    tekst = pad.read_text(encoding="utf-8")
    if MERK in tekst:
        tekst = tekst[:tekst.index(MERK)]
    blok = [MERK]
    for sleutel in sorted(teksten, key=lambda s: (s != "creatief", s == "creatief_af", s == "creatief_zelf")):
        blok += regels(sleutel, teksten[sleutel])
    pad.write_text(tekst.rstrip() + "\n\n" + "\n".join(blok) + "\n", encoding="utf-8")


def main():
    bron = yaml.safe_load((ROOT / "tools" / "feedback" / "creatief_bron.yaml").read_text(encoding="utf-8"))
    for les_id, inhoud in bron.items():
        map_ = ROOT / "lessen" / les_id
        if not (map_ / "les.yaml").exists():
            print("nog geen hoofdstuk:", les_id)
            continue
        cfg = {k: inhoud[k] for k in ("scene", "weergave", "controles") if k in inhoud}
        (map_ / "creatief.yaml").write_text(
            "# Creatieve opdracht (D-70). De teksten staan in teksten.nl.yaml en teksten.en.yaml onder creatief*.\n"
            + yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False, width=140), encoding="utf-8")
        for taal in ("nl", "en"):
            schrijf_teksten(map_ / f"teksten.{taal}.yaml", inhoud[taal])
    print("geschreven:", len(bron))


if __name__ == "__main__":
    main()
