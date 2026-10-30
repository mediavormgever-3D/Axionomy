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
    regio: set = field(default_factory=set)        # eigenschap van SpaceView3D, bijv. show_region_toolbar
    gereedschappen: set = field(default_factory=set)  # tool-ID's die de Toolbar toont
    header: set = field(default_factory=set)       # elementen in de header van de viewport
    menu: dict = field(default_factory=dict)       # menunaam → lijst items
    editors: set = field(default_factory=set)      # extra editors, bijv. OUTLINER
    tabs: set = field(default_factory=set)         # tabs in de Properties-editor, bijv. OBJECT
    panels: set = field(default_factory=set)       # panels in de Properties-editor, bijv. OBJECT_PT_transform
    voorkeuren: set = field(default_factory=set)   # voorkeuren die aan staan, bijv. view.show_navigate_ui
    invoer: dict = field(default_factory=dict)     # shader-node → invoer in de Material-tab, bijv. Base Color


def bereken(register, ontgrendeld, tijdelijk_uit=(), les_id=None):
    """Interface voor alle ontgrendelde ID's, min wat een stap tijdelijk uitzet.

    Een item met `alleen_in` geldt alleen in die hoofdstukken (bijv. de rood-blauwe
    Face Orientation-overlay alleen in H21; anders kleurt hij elk later model).
    """
    interface = Interface()
    for ui_id in ontgrendeld:
        if ui_id in tijdelijk_uit:
            continue
        item = register.get(ui_id)
        if item is None:
            continue
        if item.get("alleen_in") and les_id not in item["alleen_in"]:
            continue
        mechanisme = item["mechanisme"]
        if mechanisme == "overlay":
            interface.overlay[item["eigenschap"]] = True
        elif mechanisme == "gizmo":
            interface.gizmos.add(item["eigenschap"])
        elif mechanisme == "leerpadknop":
            interface.knoppen.add(item["knop"])
        elif mechanisme == "regio":
            interface.regio.add(item["eigenschap"])
        elif mechanisme == "gereedschap":
            interface.gereedschappen.update(item["tools"])
            interface.regio.add("show_region_toolbar")  # gereedschap staat in de Toolbar
        elif mechanisme == "header":
            interface.header.add(item["element"])
        elif mechanisme == "menu":
            interface.menu.setdefault(item["menu"], []).extend(item["items"])
        elif mechanisme == "editor":
            interface.editors.add(item["soort"])
        elif mechanisme == "voorkeur":
            interface.voorkeuren.add(item["pad"])
        elif mechanisme == "invoer":
            interface.invoer.setdefault(item["node"], set()).update(item["invoer"])
        interface.toetsen.extend(item.get("toetsen", []) or [])
        interface.tabs.update(item.get("tabs", []) or [])
        interface.header.update(item.get("header_elementen", []) or [])  # bijv. Edit Mode: Tab én knoppen
        interface.panels.update(item.get("panels", []) or [])
    return interface


def naam(register, ui_id):
    """Engelse naam van een UI-element voor in de uitleg ("dit heet de Toolbar")."""
    item = register.get(ui_id) or {}
    return item.get("naam", ui_id)
