# SPDX-License-Identifier: GPL-3.0-or-later
"""Verdieping per onderwerp (D-74): mini-hoofdstukken die een student kan kiezen, naast de leerlijn.

Een verdieping staat in lessen/<hoofdstuk>/verdieping/<naam>/ en heeft dezelfde vorm als een hoofdstuk:
les.yaml, teksten.nl.yaml, teksten.en.yaml en eventueel audio. Daarbij hoort:

    soort: workflow          # techniek, workflow, best_practice of inspiratie
    minuten: 8
    volgorde: 2
    voorbeeld: voorbeeld.py  # optioneel: bouwt een scene om uit elkaar te halen, met een functie bouw()

Geen enkel hoofdstuk rekent op een verdieping. Wat een verdieping openzet, is daarna weer dicht, en de
voortgang houdt verdiepingen apart bij. Zonder bpy, zodat de validator dit overal kan gebruiken.
"""

import importlib.util

SOORTEN = {"techniek": "Meer gereedschap", "workflow": "Workflow", "best_practice": "Best practice", "inspiratie": "Inspiratie"}
ICONEN = {"techniek": 'TOOL_SETTINGS', "workflow": 'SEQ_STRIP_DUPLICATE', "best_practice": 'CHECKBOX_HLT', "inspiratie": 'LIGHT'}
VELDEN = {"soort", "minuten", "volgorde", "voorbeeld"}


def bouw_voorbeeld(les):
    """Voer voorbeeld.py van een verdieping uit: dat maakt de scene om uit elkaar te halen."""
    naam = les.get("voorbeeld")
    if not naam:
        return
    pad = les["_map"] / naam
    spec = importlib.util.spec_from_file_location("leerpad_voorbeeld_" + les["id"].replace("-", "_").replace("/", "_"), pad)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.bouw()


def valideer(les, plek, fouten):
    if les.get("soort") not in SOORTEN:
        fouten.append(f"{plek}: soort is een van {', '.join(sorted(SOORTEN))}")
    if not isinstance(les.get("minuten"), int):
        fouten.append(f"{plek}: minuten is een heel getal")
    if les.get("demo"):
        fouten.append(f"{plek}: een verdieping heeft geen demo; gebruik voorbeeld")
    if les.get("voorbeeld") and not (les["_map"] / les["voorbeeld"]).exists():
        fouten.append(f"{plek}: voorbeeld {les['voorbeeld']!r} bestaat niet")
    for stap in les.get("stappen") or []:
        if isinstance(stap, dict) and stap.get("soort", "gewoon") != "gewoon":
            fouten.append(f"{plek} › {stap.get('id', '?')}: een verdieping heeft alleen gewone stappen")
