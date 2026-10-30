# SPDX-License-Identifier: GPL-3.0-or-later
"""Interface verbergen en tonen: voorkeuren, indeling, regio's, gizmo's en overlays.

Bevindingen uit de PoC (docs/01-poc-onthulling.md):
- Altijd met `window` in de context: de update van bijv. `show_region_header` gebruikt het
  actieve venster, en vanuit een timer is dat leeg → crash.
- Bewust géén `area` in de context: dan verbergt Blender de regio met een fade-animatie, en
  een tweede wijziging tijdens die animatie zet de regio weer aan (screen_ops.cc:7415).
- Alleen schrijven als de waarde verschilt: elke schrijfactie start een update.
"""

import bpy

# Gizmo's die een les kan ontgrendelen; de rest blijft altijd uit.
OBJECT_GIZMOS = ("show_gizmo_object_translate", "show_gizmo_object_rotate", "show_gizmo_object_scale")
GIZMOS = OBJECT_GIZMOS + ("show_gizmo_navigate",)
_ALTIJD_UIT_GIZMOS = ("show_gizmo_tool",
                      "show_gizmo_camera_lens", "show_gizmo_camera_dof_distance",
                      "show_gizmo_light_size", "show_gizmo_light_look_at",
                      "show_gizmo_empty_image", "show_gizmo_empty_force_field", "show_gizmo_modifier")
_OVERLAY_ONTGRENDELBAAR = ("show_axis_x", "show_axis_y", "show_axis_z")
_OVERLAY_UIT = ("show_cursor", "show_text", "show_stats")


def zet_voorkeuren():
    """Voorkeuren voor het hele pakket. Worden nooit opgeslagen (D-04)."""
    prefs = bpy.context.preferences
    prefs.use_preferences_save = False
    prefs.view.show_splash = False
    prefs.view.use_save_prompt = False
    prefs.view.show_navigate_ui = False   # alleen de assen van de navigatie-gizmo, geen extra knoppen
    prefs.inputs.use_auto_perspective = True  # aanzicht via de gizmo = orthografisch (H03)
    prefs.apps.show_corner_split = False
    prefs.apps.show_edge_resize = False
    prefs.apps.show_regions_visibility_toggle = False


def maak_layout(window):
    """Sluit alle editors behalve de 3D-viewport (de fabrieksindeling heeft er vier)."""
    screen = window.screen
    for _ in range(10):
        overige = [area for area in screen.areas if area.type != 'VIEW_3D']
        if not overige:
            return
        gesloten = False
        for area in overige:
            with bpy.context.temp_override(window=window, screen=screen, area=area):
                if bpy.ops.screen.area_close.poll():
                    bpy.ops.screen.area_close()
                    gesloten = True
                    break
        if not gesloten:
            return


def _zet(data, naam, waarde):
    if getattr(data, naam) != waarde:
        setattr(data, naam, waarde)


def zet_scherm(window, interface):
    """Verberg alles in de viewport behalve het grid, plus wat `interface` ontgrendelt."""
    screen = window.screen
    with bpy.context.temp_override(window=window, screen=screen):
        _zet(screen, "show_statusbar", False)
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            _zet(area, "show_menus", False)
            space = area.spaces.active
            for naam in ("show_region_header", "show_region_toolbar", "show_region_ui",
                         "show_region_tool_header", "show_region_hud"):
                _zet(space, naam, False)

            for naam in GIZMOS:
                _zet(space, naam, naam in interface.gizmos)
            for naam in _ALTIJD_UIT_GIZMOS:
                _zet(space, naam, False)
            # De object-pijlen zijn een "context"-gizmo: zonder deze vlag tekent Blender ze niet
            # (transform_gizmo_3d.cc, WIDGETGROUP_gizmo_poll_context).
            _zet(space, "show_gizmo_context", bool(interface.gizmos & set(OBJECT_GIZMOS)))
            _zet(space, "show_gizmo", bool(interface.gizmos))

            ov = space.overlay
            _zet(ov, "show_overlays", True)
            _zet(ov, "show_floor", True)
            for naam in _OVERLAY_ONTGRENDELBAAR:
                _zet(ov, naam, bool(interface.overlay.get(naam, False)))
            for naam in _OVERLAY_UIT:
                _zet(ov, naam, False)
            area.tag_redraw()


def viewport(window):
    """(area, region, space) van de 3D-viewport in dit venster, of (None, None, None)."""
    for area in window.screen.areas:
        if area.type == 'VIEW_3D':
            for region in area.regions:
                if region.type == 'WINDOW':
                    return area, region, area.spaces.active
    return None, None, None
