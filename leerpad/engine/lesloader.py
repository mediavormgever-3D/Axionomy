# SPDX-License-Identifier: GPL-3.0-or-later
"""Lessen en het UI-register inlezen uit lessen/ (alleen data, geen logica)."""

import json
from pathlib import Path

from ..vendor import yaml
from . import validatie

PAKKETMAP = Path(__file__).resolve().parents[2]
LESSENMAP = PAKKETMAP / "lessen"


def laad_yaml(pad):
    with open(pad, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def laad_register(map_=LESSENMAP):
    return laad_yaml(map_ / "_ui_register.yaml")


def laad_leerfasen(map_=LESSENMAP):
    """De groepen in het menu Hoofdstukken: [{naam, van, tot}]."""
    pad = map_ / "_leerfasen.yaml"
    return laad_yaml(pad) if pad.exists() else []


def laad_lessen(map_=LESSENMAP):
    lessen = []
    for d in sorted(p for p in map_.iterdir() if p.is_dir()):
        if not (d / "les.yaml").exists():
            continue
        les = laad_yaml(d / "les.yaml")
        les["_map"] = d
        teksten = d / "teksten.nl.yaml"
        les["_teksten"] = laad_yaml(teksten) if teksten.exists() else {}
        index = d / "audio" / "index.json"
        les["_audio"] = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
        lessen.append(les)
    lessen.sort(key=lambda les: les.get("nummer", 0))
    return lessen


def laad_alles(map_=LESSENMAP):
    """(register, lessen, fouten). Bij fouten gebruikt de motor de lessen niet."""
    register = laad_register(map_)
    lessen = laad_lessen(map_)
    return register, lessen, validatie.valideer(register, lessen)


def zinnen(les, sleutel):
    """Alle zinnen van een tekst: eerst `waarom`, dan `hoe` (D-16). Een lijst mag ook."""
    tekst = les["_teksten"].get(sleutel, [])
    if isinstance(tekst, dict):
        return list(tekst.get("waarom", [])) + list(tekst.get("hoe", []))
    return list(tekst)


def opdracht(les, sleutel):
    """Alleen het `hoe`-deel: dat blijft in beeld als geheugensteun."""
    tekst = les["_teksten"].get(sleutel, [])
    if isinstance(tekst, dict):
        return list(tekst.get("hoe", []))
    return []
