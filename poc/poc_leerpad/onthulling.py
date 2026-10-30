# SPDX-License-Identifier: GPL-3.0-or-later
"""Interface verbergen en tonen: voorkeuren, indeling, regio's, gizmo's en overlays."""

import bpy


def zet_voorkeuren():
    """Voorkeuren voor het hele pakket. Worden nooit opgeslagen (D-04)."""
    prefs = bpy.context.preferences
    prefs.use_preferences_save = False
    prefs.view.show_splash = False
    prefs.view.use_save_prompt = False
    prefs.view.show_navigate_ui = False
    prefs.apps.show_corner_split = False
    prefs.apps.show_edge_resize = False
    prefs.apps.show_regions_visibility_toggle = False


def maak_scene_leeg():
    """De fabrieksscene heeft een kubus, camera en lamp; H01 begint met een lege ruimte."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)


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
    """Alleen schrijven als het verschilt: elke schrijfactie start een update in Blender."""
    if getattr(data, naam) != waarde:
        setattr(data, naam, waarde)


def zet_scherm(window, overlay):
    """Verberg alles in de viewport behalve het grid, plus wat `overlay` ontgrendelt.

    PoC-bevindingen:
    - Altijd met `window` in de context: de update van bijv. `show_region_header`
      gebruikt het actieve venster, en vanuit een timer is dat leeg → crash.
    - Bewust géén `area` in de context: dan verbergt Blender de regio met een fade-animatie,
      en een tweede wijziging tijdens die animatie zet de regio weer aan (screen_ops.cc:7415).
    """
    screen = window.screen
    with bpy.context.temp_override(window=window, screen=screen):
        _zet(screen, "show_statusbar", False)
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            _zet(area, "show_menus", False)
            space = area.spaces.active
            for naam in ("show_region_header", "show_region_toolbar", "show_region_ui",
                         "show_region_tool_header", "show_region_hud", "show_gizmo"):
                _zet(space, naam, False)

            ov = space.overlay
            _zet(ov, "show_overlays", True)
            _zet(ov, "show_floor", True)
            for naam in ("show_axis_x", "show_axis_y", "show_axis_z"):
                _zet(ov, naam, overlay.get(naam, False))
            for naam in ("show_cursor", "show_text", "show_stats"):
                _zet(ov, naam, False)
            area.tag_redraw()
