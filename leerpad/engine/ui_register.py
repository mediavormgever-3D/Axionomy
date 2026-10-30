# SPDX-License-Identifier: GPL-3.0-or-later
"""UI-register: van een set ontgrendelde UI-ID's naar wat de motor moet aanzetten (§2.4, D-08).

Lessen noemen alleen ID's (`gizmo.verplaats`); hoe zo'n ID werkt, staat in
lessen/_ui_register.yaml. Deze module vertaalt een set ID's naar een `Interface`.
"""

from dataclasses import dataclass, field


@dataclass
class Interface:
    overlay: dict = field(default_factory=dict)   # eigenschap van space.overlay → True
    gizmos: set = field(default_factory=set)       # eigenschap van SpaceView3D, bijv. show_gizmo_object_translate
    toetsen: list = field(default_factory=list)    # toets-beschrijvingen voor de whitelist
    knoppen: set = field(default_factory=set)      # leerpadknoppen, bijv. beginbeeld


def bereken(register, ontgrendeld, tijdelijk_uit=()):
    """Interface voor alle ontgrendelde ID's, min wat een stap tijdelijk uitzet."""
    interface = Interface()
    for ui_id in ontgrendeld:
        if ui_id in tijdelijk_uit:
            continue
        item = register.get(ui_id)
        if item is None:
            continue
        mechanisme = item["mechanisme"]
        if mechanisme == "overlay":
            interface.overlay[item["eigenschap"]] = True
        elif mechanisme == "gizmo":
            interface.gizmos.add(item["eigenschap"])
        elif mechanisme == "leerpadknop":
            interface.knoppen.add(item["knop"])
        interface.toetsen.extend(item.get("toetsen", []) or [])
    return interface


def naam(register, ui_id):
    """Engelse naam van een UI-element voor in de uitleg ("dit heet de Toolbar")."""
    item = register.get(ui_id) or {}
    return item.get("naam", ui_id)
