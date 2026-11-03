# SPDX-License-Identifier: GPL-3.0-or-later
"""Wat creatief.yaml van een hoofdstuk mag bevatten, en de controle daarop. Zonder bpy.

    scene: leeg            # leeg, begin (de beginscene) of houden (de scene van de eindopdracht)
    weergave: MATERIAL     # hoe het model kijkt: SOLID, MATERIAL of RENDERED
    controles:
      - {id: drie, scene: {objecten: {soort: MESH, minimaal: 3}}}
      - {id: dak, beeld: "Does the building have a roof?"}

Elke controle heeft een tekst creatief_<id> in teksten.nl.yaml en teksten.en.yaml. Daarnaast zijn er
de teksten creatief (de opdracht), creatief_af (alles lijkt in orde) en, als er beeldvragen zijn,
creatief_zelf (wat de student zelf moet bekijken als er geen model is).
"""

from . import schema

# Controles op de scene die niet naar een bepaald object verwijzen: de student kiest zijn eigen namen.
# vorm: zoals in schema.PREDICATEN
SCENEPREDICATEN = {
    "objecten": {"verplicht": set(), "optioneel": {"soort", "minimaal", "maximaal"}},
    "nieuwe_objecten": {"verplicht": {"minimaal"}, "optioneel": {"soort"}},
    "verspreid": {"verplicht": {"minimaal"}, "optioneel": set()},
    "hoogte": {"verplicht": {"minimaal"}, "optioneel": set()},
    "kleuren": {"verplicht": {"minimaal"}, "optioneel": set()},
    "materialen": {"verplicht": {"minimaal"}, "optioneel": set()},
    "glans_verschilt": {"verplicht": set(), "optioneel": {"minimaal"}},
    "metaal": {"verplicht": set(), "optioneel": set()},
    "afbeelding_op_object": {"verplicht": set(), "optioneel": {"minimaal"}},
    "nodes": {"verplicht": {"soort"}, "optioneel": {"minimaal"}},
    "gedraaid_object": {"verplicht": set(), "optioneel": {"minimaal"}},
    "geschaald_object": {"verplicht": set(), "optioneel": {"minimaal"}},
    "verschillende_groottes": {"verplicht": set(), "optioneel": {"minimaal"}},
    "kinderen": {"verplicht": set(), "optioneel": {"minimaal"}},
    "collecties": {"verplicht": set(), "optioneel": {"minimaal"}},
    "bewerkt": {"verplicht": set(), "optioneel": {"minimaal_vertices"}},
    "gladde_objecten": {"verplicht": set(), "optioneel": {"minimaal"}},
    "modifiers": {"verplicht": {"soort"}, "optioneel": {"minimaal"}},
    "lampen": {"verplicht": set(), "optioneel": {"minimaal", "warm"}},
    "camera_kijkt": {"verplicht": set(), "optioneel": set()},
    "animatie": {"verplicht": set(), "optioneel": {"minimaal_keyframes", "objecten"}},
    "ingekleurd_uv": {"verplicht": set(), "optioneel": set()},
    "seams_ergens": {"verplicht": set(), "optioneel": {"minimaal"}},
    "botten_ergens": {"verplicht": set(), "optioneel": {"minimaal"}},
    "curves_ergens": {"verplicht": set(), "optioneel": {"minimaal"}},
    "kijkt_anders": {"verplicht": set(), "optioneel": {"minimaal"}},
    "verplaatst_object": {"verplicht": {"minimaal"}, "optioneel": set()},
    "schuin_object": {"verplicht": set(), "optioneel": set()},
    "uitgerekt_object": {"verplicht": set(), "optioneel": {"minimaal"}},
    "vervormd": {"verplicht": {"minimaal"}, "optioneel": set()},
    "eigen_namen": {"verplicht": {"minimaal"}, "optioneel": set()},
    "punten_geselecteerd": {"verplicht": set(), "optioneel": {"minimaal", "maximaal"}},
    "normalen_goed": {"verplicht": set(), "optioneel": set()},
    "camera_lens_anders": {"verplicht": set(), "optioneel": set()},
    "uv_anders": {"verplicht": set(), "optioneel": set()},
    "animatie_van": {"verplicht": {"pad"}, "optioneel": set()},
    "interpolaties": {"verplicht": {"minimaal"}, "optioneel": set()},
    "pose_veranderd": {"verplicht": set(), "optioneel": set()},
    "curve_dik": {"verplicht": set(), "optioneel": set()},
    "geo_node": {"verplicht": {"soort"}, "optioneel": {"minimaal"}},
    "rigid_bodies": {"verplicht": {"soort"}, "optioneel": {"minimaal"}},
    "deeltjes": {"verplicht": set(), "optioneel": set()},
    "minder_vlakken": {"verplicht": set(), "optioneel": {"factor"}},
    "compositor_node": {"verplicht": {"soort"}, "optioneel": set()},
}

SCENEKEUZES = {"leeg", "begin", "houden"}
WEERGAVEN = {"SOLID", "MATERIAL", "RENDERED"}
VELDEN = {"scene", "weergave", "controles"}
CONTROLEVELDEN = {"id", "scene", "beeld"}


def _valideer_scene(pred, plek, fouten):
    if not isinstance(pred, dict) or len(pred) != 1:
        fouten.append(f"{plek}: een controle is precies één sleutel")
        return
    naam, arg = next(iter(pred.items()))
    if naam in ("alle", "een_van"):
        if not isinstance(arg, list) or not arg:
            fouten.append(f"{plek} › {naam}: verwacht een lijst")
            return
        for i, deel in enumerate(arg):
            _valideer_scene(deel, f"{plek} › {naam}[{i}]", fouten)
    elif naam == "niet":
        _valideer_scene(arg, f"{plek} › niet", fouten)
    elif naam in SCENEPREDICATEN:
        vorm = SCENEPREDICATEN[naam]
        arg = arg or {}
        if not isinstance(arg, dict):
            fouten.append(f"{plek} › {naam}: verwacht velden")
            return
        for veld in vorm["verplicht"] - set(arg):
            fouten.append(f"{plek} › {naam}: veld {veld!r} ontbreekt")
        for veld in set(arg) - vorm["verplicht"] - vorm["optioneel"]:
            fouten.append(f"{plek} › {naam}: onbekend veld {veld!r}")
    elif naam not in schema.PREDICATEN:
        fouten.append(f"{plek}: onbekende controle {naam!r}")
    else:
        vorm = schema.PREDICATEN[naam]
        if isinstance(vorm, dict) and "object" in vorm["verplicht"]:
            fouten.append(f"{plek}: {naam} noemt een object; de student kiest zijn eigen namen")


def valideer_les(les, fouten):
    cfg = les.get("_creatief")
    if cfg is None:
        return
    plek = f"{les.get('id', '?')}/creatief.yaml"
    if not isinstance(cfg, dict):
        fouten.append(f"{plek}: verwacht velden")
        return
    for veld in set(cfg) - VELDEN:
        fouten.append(f"{plek}: onbekend veld {veld!r}")
    if cfg.get("scene", "leeg") not in SCENEKEUZES:
        fouten.append(f"{plek}: scene is een van {', '.join(sorted(SCENEKEUZES))}")
    if cfg.get("weergave", "MATERIAL") not in WEERGAVEN:
        fouten.append(f"{plek}: weergave is een van {', '.join(sorted(WEERGAVEN))}")
    teksten = les.get("_teksten", {})
    controles = cfg.get("controles") or []
    if not controles:
        fouten.append(f"{plek}: er is minstens één controle nodig")
    gezien, beeld = set(), False
    for i, c in enumerate(controles):
        cplek = f"{plek} › controles[{i}]"
        if not isinstance(c, dict) or not c.get("id"):
            fouten.append(f"{cplek}: verwacht id en scene of beeld")
            continue
        for veld in set(c) - CONTROLEVELDEN:
            fouten.append(f"{cplek}: onbekend veld {veld!r}")
        if c["id"] in gezien:
            fouten.append(f"{cplek}: id {c['id']!r} komt twee keer voor")
        gezien.add(c["id"])
        if ("scene" in c) == ("beeld" in c):
            fouten.append(f"{cplek}: precies één van scene en beeld")
        if "scene" in c:
            _valideer_scene(c["scene"], cplek, fouten)
        if "beeld" in c:
            beeld = True
            if not (isinstance(c["beeld"], str) and c["beeld"].endswith("?")):
                fouten.append(f"{cplek}: beeld is een Engelse ja/nee-vraag met vraagteken")
        if f"creatief_{c['id']}" not in teksten:
            fouten.append(f"{cplek}: tekst creatief_{c['id']} ontbreekt in teksten.nl.yaml")
    nodig = ["creatief", "creatief_af"] + (["creatief_zelf"] if beeld else [])
    for sleutel in nodig:
        if sleutel not in teksten:
            fouten.append(f"{plek}: tekst {sleutel} ontbreekt in teksten.nl.yaml")
