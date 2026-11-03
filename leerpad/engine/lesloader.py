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


def _vervang_namen(data, namen):
    """Elke tekst die precies een naam is (bijv. het object Doos), diep in lijsten en dicts."""
    if isinstance(data, str):
        return namen.get(data, data)
    if isinstance(data, list):
        return [_vervang_namen(x, namen) for x in data]
    if isinstance(data, dict):
        return {k: _vervang_namen(v, namen) for k, v in data.items()}
    return data


def _leg_taal_over(les, map_, taal):
    """Teksten uit teksten.<taal>.yaml over de Nederlandse heen, plus titel, links en namen (D-63)."""
    pad = map_ / f"teksten.{taal}.yaml"
    if not pad.exists():
        return
    vertaling = laad_yaml(pad)
    meta = vertaling.pop("_les", {}) or {}
    links = vertaling.pop("_links", {}) or {}
    namen = vertaling.pop("_namen", {}) or {}
    les["_teksten"].update(vertaling)
    les["titel"] = meta.get("titel", les.get("titel"))
    les["leerdoel"] = meta.get("leerdoel", les.get("leerdoel"))
    for stap in les.get("stappen") or []:
        for soort in ("herhaling", "verdieping"):
            for item in stap.get(soort) or []:
                item["titel"] = links.get(item.get("titel"), item.get("titel"))
    if namen:  # bijv. Doos → Box: in de scene en in de controles, want de student typt die naam
        les["beginscene"] = _vervang_namen(les.get("beginscene") or [], namen)
        les["stappen"] = _vervang_namen(les.get("stappen") or [], namen)
    les["_namen_vertaald"] = bool(namen)


def laad_verdiepingen(les, taal="nl"):
    """De verdiepingen van een hoofdstuk, op volgorde (D-74)."""
    basis = les["_map"] / "verdieping"
    if not basis.is_dir():
        return []
    uit = []
    for d in sorted(p for p in basis.iterdir() if (p / "les.yaml").exists()):
        v = laad_yaml(d / "les.yaml")
        v.update(_map=d, id=f"{les['id']}/{d.name}", nummer=les["nummer"], _hoofdstuk=les["id"])
        teksten = d / "teksten.nl.yaml"
        v["_teksten"] = laad_yaml(teksten) if teksten.exists() else {}
        if taal != "nl":
            _leg_taal_over(v, d, taal)
        index = d / "audio" / f"index.{taal}.json"
        v["_audio"] = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
        uit.append(v)
    uit.sort(key=lambda v: (v.get("volgorde", 99), v["id"]))
    return uit


def laad_lessen(map_=LESSENMAP, taal="nl"):
    lessen = []
    for d in sorted(p for p in map_.iterdir() if p.is_dir()):
        if not (d / "les.yaml").exists():
            continue
        les = laad_yaml(d / "les.yaml")
        les["_map"] = d
        teksten = d / "teksten.nl.yaml"
        les["_teksten"] = laad_yaml(teksten) if teksten.exists() else {}
        if taal != "nl":
            _leg_taal_over(les, d, taal)
        index = d / "audio" / f"index.{taal}.json"
        les["_audio"] = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
        creatief = d / "creatief.yaml"
        if creatief.exists():  # D-70
            les["_creatief"] = laad_yaml(creatief)
        les["_verdiepingen"] = laad_verdiepingen(les, taal)
        lessen.append(les)
    lessen.sort(key=lambda les: les.get("nummer", 0))
    return lessen


def laad_alles(map_=LESSENMAP, taal="nl"):
    """(register, lessen, fouten). Bij fouten gebruikt de motor de lessen niet."""
    register = laad_register(map_)
    lessen = laad_lessen(map_, taal)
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
