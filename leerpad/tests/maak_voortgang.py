# SPDX-License-Identifier: GPL-3.0-or-later
"""Maak een voortgangsbestand "klaar tot en met hoofdstuk N", als startpunt voor een scenariotest.

    app\\blender\\5.2\\python\\bin\\python.exe -I leerpad\\tests\\maak_voortgang.py 33

Ontgrendeld komt uit de lessen zelf, zodat het bestand niet uit de pas kan lopen.
"""

import json
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[1]))

from leerpad.engine import lesloader  # noqa: E402

n = int(sys.argv[1])
taal = sys.argv[2] if len(sys.argv) > 2 else None
_, lessen, fouten = lesloader.laad_alles()
assert not fouten, fouten
voorbeeld = {"status": "klaar", "voltooide_stappen": [], "hints": 0, "resets": 0, "seconden": 300,
             "gestart": "2026-10-30T12:00:00", "klaar": "2026-10-30T12:05:00"}
voortgang = {"schema": 1, "naam": "Test Student", "aangemaakt": "2026-10-30T12:00:00", "ontgrendeld": [],
             "huidig": {"hoofdstuk": next(les["id"] for les in lessen if les["nummer"] > n), "stap": 0},
             "hoofdstukken": {}}
for les in lessen:
    if les["nummer"] > n:
        break
    voortgang["hoofdstukken"][les["id"]] = dict(voorbeeld)
    for stap in les["stappen"]:
        if stap.get("nieuw") and stap["nieuw"] not in voortgang["ontgrendeld"]:
            voortgang["ontgrendeld"].append(stap["nieuw"])
if taal:
    voortgang["taal"] = taal
pad = HIER / f"voortgang_na_h{n:02d}{'_' + taal if taal else ''}.json"
pad.write_text(json.dumps(voortgang, ensure_ascii=False, indent=1), encoding="utf-8")
print(pad.name, len(voortgang["ontgrendeld"]), "ontgrendeld; begint bij", voortgang["huidig"]["hoofdstuk"])
