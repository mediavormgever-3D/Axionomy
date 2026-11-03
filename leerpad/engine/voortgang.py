# SPDX-License-Identifier: GPL-3.0-or-later
"""Voortgang van de student: één JSON-bestand met schemaversie, atomisch, met back-up (D-12).

Het bestand staat in %APPDATA%\\Blenama4D\\voortgang.json, buiten de pakketmap (D-04),
zodat het een nieuwe versie van het pakket overleeft.
"""

import json
import os
import shutil
from datetime import datetime

from .. import platform

SCHEMA = 1


def _nu():
    return datetime.now().isoformat(timespec="seconds")


def nieuw():
    return {
        "schema": SCHEMA,
        "naam": "",
        "taal": "nl",
        "aangemaakt": _nu(),
        "ontgrendeld": [],
        "huidig": {"hoofdstuk": None, "stap": 0},
        "hoofdstukken": {},
        "verdiepingen": {},
    }


def pad():
    return platform.gebruikersmap() / "voortgang.json"


def _lees(bestand):
    with open(bestand, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or data.get("schema") != SCHEMA:
        raise ValueError("onbekend schema")
    # Ontbrekende sleutels aanvullen, zodat een ouder of handmatig gewijzigd bestand blijft werken.
    basis = nieuw()
    for sleutel, waarde in basis.items():
        data.setdefault(sleutel, waarde)
    return data


def laad():
    """Laad de voortgang. Is het bestand kapot, dan de back-up; anders een nieuwe voortgang.

    Geeft (voortgang, melding) terug; melding is None als alles in orde was.
    """
    bestand = pad()
    if not bestand.exists():
        return nieuw(), None
    try:
        return _lees(bestand), None
    except (OSError, ValueError):
        pass
    backup = bestand.with_suffix(".json.bak")
    try:
        return _lees(backup), "Je voortgang was beschadigd; de vorige versie is teruggezet."
    except (OSError, ValueError):
        kapot = bestand.with_name(f"voortgang-kapot-{datetime.now():%Y%m%d-%H%M%S}.json")
        try:
            shutil.copyfile(bestand, kapot)
        except OSError:
            pass
        return nieuw(), "Je voortgang kon niet worden gelezen; je begint opnieuw. Het oude bestand is bewaard."


def bewaar(data):
    """Atomisch: eerst naar een tijdelijk bestand, dan vervangen; de vorige versie wordt back-up."""
    bestand = pad()
    bestand.parent.mkdir(parents=True, exist_ok=True)
    tijdelijk = bestand.with_suffix(".json.tmp")
    with open(tijdelijk, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    if bestand.exists():
        shutil.copyfile(bestand, bestand.with_suffix(".json.bak"))
    os.replace(tijdelijk, bestand)


def hoofdstuk(data, les_id):
    """Gegevens van één hoofdstuk; wordt aangemaakt als het er nog niet is.

    Een verdieping (id met een /) staat apart: die telt niet mee voor de leerlijn of de voortgangskaart.
    """
    return data["verdiepingen" if "/" in les_id else "hoofdstukken"].setdefault(les_id, {
        "status": "bezig",
        "voltooide_stappen": [],
        "hints": 0,
        "resets": 0,
        "seconden": 0.0,
        "gestart": _nu(),
        "klaar": None,
    })


def markeer_stap(data, les_id, stap_id):
    h = hoofdstuk(data, les_id)
    if stap_id not in h["voltooide_stappen"]:
        h["voltooide_stappen"].append(stap_id)


def markeer_klaar(data, les_id):
    h = hoofdstuk(data, les_id)
    h["status"] = "klaar"
    h["klaar"] = h["klaar"] or _nu()


def ontgrendel(data, ui_ids):
    for ui_id in ui_ids:
        if ui_id and ui_id not in data["ontgrendeld"]:
            data["ontgrendeld"].append(ui_id)
