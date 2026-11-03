# SPDX-License-Identifier: GPL-3.0-or-later
"""Interface verbergen en tonen: voorkeuren, indeling, regio's, gizmo's en overlays.

Bevindingen uit de PoC (docs/01-poc-onthulling.md):
- Altijd met `window` in de context: de update van bijv. `show_region_header` gebruikt het
  actieve venster, en vanuit een timer is dat leeg → crash.
- Bewust géén `area` in de context: dan verbergt Blender de regio met een fade-animatie, en
  een tweede wijziging tijdens die animatie zet de regio weer aan (screen_ops.cc:7415).
- Alleen schrijven als de waarde verschilt: elke schrijfactie start een update.
"""

import os

import bpy

from .. import platform
from .schema import PROPERTIES_TABS

# Gizmo's die een les kan ontgrendelen; de rest blijft altijd uit.
OBJECT_GIZMOS = ("show_gizmo_object_translate", "show_gizmo_object_rotate", "show_gizmo_object_scale")
GIZMOS = OBJECT_GIZMOS + ("show_gizmo_navigate",)
_ALTIJD_UIT_GIZMOS = ("show_gizmo_camera_lens", "show_gizmo_camera_dof_distance",
                      "show_gizmo_light_size", "show_gizmo_light_look_at",
                      "show_gizmo_empty_image", "show_gizmo_empty_force_field", "show_gizmo_modifier")
NODE_EDITORS = {'ShaderNodeTree', 'GeometryNodeTree', 'CompositorNodeTree'}

# Overlays die standaard uit staan; een les kan ze aanzetten (bijv. de 3D Cursor in H07).
_OVERLAY_BASIS_UIT = ("show_axis_x", "show_axis_y", "show_axis_z", "show_cursor", "show_text", "show_stats",
                      "show_face_orientation")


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
    # Open in een Image Texture-node begint in Afbeeldingen\Blenama4D\Textures (image_open_invoke
    # gebruikt deze map; gemeten). Daar zet de motor de textures van een hoofdstuk neer.
    prefs.filepaths.texture_directory = str(platform.texturemap()) + os.sep


def zet_voorkeuren_interface(interface):
    """Voorkeuren die een les kan aanzetten (bijv. de camera- en perspectiefknoppen bij de gizmo)."""
    prefs = bpy.context.preferences
    _zet(prefs.view, "show_navigate_ui", "view.show_navigate_ui" in interface.voorkeuren)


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
            _zet(space, "show_region_header", bool(interface.header))
            _zet(space, "show_region_toolbar", "show_region_toolbar" in interface.regio)
            # De kwastenbalk van Sculpt Mode (asset shelf) legt zich over de ondertitels; de spatiebalk opent hem los.
            for naam in ("show_region_ui", "show_region_tool_header", "show_region_hud", "show_region_asset_shelf"):
                _zet(space, naam, naam in interface.regio)

            for naam in GIZMOS:
                _zet(space, naam, naam in interface.gizmos)
            for naam in _ALTIJD_UIT_GIZMOS:
                _zet(space, naam, False)
            # De object-pijlen zijn een "context"-gizmo: zonder deze vlag tekent Blender ze niet
            # (transform_gizmo_3d.cc, WIDGETGROUP_gizmo_poll_context).
            _zet(space, "show_gizmo_context", bool(interface.gizmos & set(OBJECT_GIZMOS)))
            # Gereedschap in de Toolbar (Move, Rotate, Scale) heeft zijn eigen gizmo.
            _zet(space, "show_gizmo_tool", bool(interface.gereedschappen))
            _zet(space, "show_gizmo", bool(interface.gizmos or interface.gereedschappen))

            ov = space.overlay
            _zet(ov, "show_overlays", True)
            _zet(ov, "show_floor", True)
            for naam in _OVERLAY_BASIS_UIT:
                _zet(ov, naam, bool(interface.overlay.get(naam, False)))
            area.tag_redraw()
        for area in screen.areas:
            if area.type == 'OUTLINER':
                # Zonder header: geen weergavemodus (zoals Data API) en geen filter.
                _zet(area.spaces.active, "show_region_header", False)
            elif area.ui_type in NODE_EDITORS:
                # Geen header (menu's, materiaalkeuze), geen Toolbar en geen Sidebar: alleen de nodes.
                space = area.spaces.active
                for naam in ("show_region_header", "show_region_toolbar", "show_region_ui"):
                    _zet(space, naam, False)
            elif area.ui_type == 'FCURVES':
                # De bochten en de kanaallijst; header (menu's) en Sidebar blijven dicht.
                space = area.spaces.active
                for naam in ("show_region_header", "show_region_ui", "show_region_footer", "show_region_hud"):
                    if hasattr(space, naam):
                        _zet(space, naam, False)
            elif area.ui_type == 'UV':
                # Alleen de afbeelding met de UV-vorm: de header heeft menu's en keuzes voor later.
                space = area.spaces.active
                for naam in ("show_region_header", "show_region_toolbar", "show_region_ui", "show_region_tool_header",
                             "show_region_hud", "show_region_asset_shelf"):
                    if hasattr(space, naam):
                        _zet(space, naam, False)
            elif area.type == 'SEQUENCE_EDITOR':
                # Alleen de clips en het beeld: de header heeft menu's voor later.
                space = area.spaces.active
                for naam in ("show_region_header", "show_region_toolbar", "show_region_ui", "show_region_tool_header",
                             "show_region_hud", "show_region_channels", "show_region_footer"):
                    if hasattr(space, naam):
                        _zet(space, naam, False)
                _zet(space, "show_seconds", False)  # frames, net als in de Timeline
                _zet(space.timeline_overlay, "show_strip_source", False)  # anders staat het hele pad op elke clip
            elif area.ui_type == 'TIMELINE':
                # Alleen de tijdlijn zelf; zijn header (met Playback-, Keying- en View-menu's) blijft dicht.
                _zet(area.spaces.active, "show_region_header", False)
            elif area.type == 'PROPERTIES':
                space = area.spaces.active
                _zet(space, "show_region_header", False)  # geen zoekveld en geen vastpin-knop
                for tab, eigenschap in PROPERTIES_TABS.items():
                    if hasattr(space, eigenschap):
                        _zet(space, eigenschap, tab in interface.tabs)
                if interface.tabs and space.context not in interface.tabs:
                    try:
                        space.context = sorted(interface.tabs)[0]
                    except TypeError:  # tab nu niet beschikbaar (bijv. geen object geselecteerd)
                        pass


def zet_context_gizmo(space, interface, modus):
    """Object-pijlen niet in Sculpt Mode: een streek zou ze vastpakken en het object verschuiven."""
    _zet(space, "show_gizmo_context", bool(interface.gizmos & set(OBJECT_GIZMOS)) and modus != 'SCULPT')


def _splits(window, area, richting, factor, soort):
    """Splits `area` en maak van het nieuwe deel een editor van `soort`.

    Het nieuwe gebied herkennen we aan zijn pointer: direct na het splitsen kloppen de posities
    (x, width) nog niet, dus "het rechtse gebied" kiezen ging mis (gemeten).
    """
    screen = window.screen
    bestaand = {a.as_pointer() for a in screen.areas}
    with bpy.context.temp_override(window=window, screen=screen, area=area):
        bpy.ops.screen.area_split(direction=richting, factor=factor)
    nieuw = next(a for a in screen.areas if a.as_pointer() not in bestaand)
    with bpy.context.temp_override(window=window, screen=screen):
        nieuw.type = soort
    return nieuw


def _sluit(window, areas):
    for area in areas:
        with bpy.context.temp_override(window=window, screen=window.screen, area=area):
            if bpy.ops.screen.area_close.poll():
                bpy.ops.screen.area_close()


def zet_editors(window, interface):
    """Maak of sluit extra editors: de Outliner rechts, de Properties-editor daaronder."""
    screen = window.screen
    soorten = {area.type for area in screen.areas}
    if "OUTLINER" in interface.editors and "OUTLINER" not in soorten:
        area, _, _ = viewport(window)
        if area is not None:
            _splits(window, area, 'VERTICAL', 0.78, 'OUTLINER')
    if "PROPERTIES" in interface.editors and "PROPERTIES" not in soorten:
        boven = next((a for a in screen.areas if a.type == 'OUTLINER'), None)
        if boven is not None:
            # Factor ≤ 0,5: het nieuwe deel komt onder (screen_edit.cc, area_split), dus de
            # Outliner blijft boven, zoals in Blenders standaardindeling.
            _splits(window, boven, 'HORIZONTAL', 0.4, 'PROPERTIES')
        else:
            area, _, _ = viewport(window)
            if area is not None:
                _splits(window, area, 'VERTICAL', 0.75, 'PROPERTIES')
    if "TIMELINE" in interface.editors and not any(a.ui_type == 'TIMELINE' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            # Factor ≤ 0,5: het nieuwe deel (20%) komt onder de viewport, zoals in Blenders standaardindeling.
            tijdlijn = _splits(window, area, 'HORIZONTAL', 0.2, 'DOPESHEET_EDITOR')
            with bpy.context.temp_override(window=window, screen=screen):
                tijdlijn.ui_type = 'TIMELINE'
    if "SHADER" in interface.editors and not any(a.ui_type == 'ShaderNodeTree' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            # Onder de viewport (en boven de Timeline), zoals in Blenders werkruimte Shading.
            shader = _splits(window, area, 'HORIZONTAL', 0.42, 'NODE_EDITOR')
            with bpy.context.temp_override(window=window, screen=screen):
                shader.ui_type = 'ShaderNodeTree'
    if "SHADER" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.ui_type == 'ShaderNodeTree'])
    if "GEOMETRIE" in interface.editors and not any(a.ui_type == 'GeometryNodeTree' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            geometrie = _splits(window, area, 'HORIZONTAL', 0.42, 'NODE_EDITOR')
            with bpy.context.temp_override(window=window, screen=screen):
                geometrie.ui_type = 'GeometryNodeTree'
    if "GEOMETRIE" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.ui_type == 'GeometryNodeTree'])
    if "COMPOSITOR" in interface.editors and not any(a.ui_type == 'CompositorNodeTree' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            compositor = _splits(window, area, 'HORIZONTAL', 0.42, 'NODE_EDITOR')
            with bpy.context.temp_override(window=window, screen=screen):
                compositor.ui_type = 'CompositorNodeTree'
    if "COMPOSITOR" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.ui_type == 'CompositorNodeTree'])
    if "VIDEO" in interface.editors and not any(a.type == 'SEQUENCE_EDITOR' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            # Blender 5: de clips horen bij een scene die aan de werkruimte hangt; zonder doet Add niets.
            window.workspace.sequencer_scene = window.scene
            video = _splits(window, area, 'HORIZONTAL', 0.45, 'SEQUENCE_EDITOR')
            video.spaces.active.view_type = 'SEQUENCER_PREVIEW'  # de clips en het beeld samen
    if "VIDEO" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.type == 'SEQUENCE_EDITOR'])
    if "GRAPH" in interface.editors and not any(a.ui_type == 'FCURVES' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            graph = _splits(window, area, 'HORIZONTAL', 0.42, 'GRAPH_EDITOR')
            with bpy.context.temp_override(window=window, screen=screen):
                graph.ui_type = 'FCURVES'
    if "GRAPH" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.ui_type == 'FCURVES'])
    if "UV" in interface.editors and not any(a.ui_type == 'UV' for a in screen.areas):
        area, _, _ = viewport(window)
        if area is not None:
            # Factor > 0,5: het nieuwe deel komt rechts. Viewport links en UV Editor rechts, naast elkaar.
            uv = _splits(window, area, 'VERTICAL', 0.52, 'IMAGE_EDITOR')
            with bpy.context.temp_override(window=window, screen=screen):
                uv.ui_type = 'UV'
    if "UV" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.ui_type == 'UV'])
    if "TIMELINE" not in interface.editors:
        _sluit(window, [a for a in screen.areas if a.ui_type == 'TIMELINE'])
    for soort in ("PROPERTIES", "OUTLINER"):
        if soort not in interface.editors:
            _sluit(window, [a for a in screen.areas if a.type == soort])


def shader_editor(window):
    """(area, region) van de node-editor in dit venster (er is er altijd hooguit één), of (None, None)."""
    for area in window.screen.areas:
        if area.ui_type in NODE_EDITORS:
            for region in area.regions:
                if region.type == 'WINDOW':
                    return area, region
    return None, None


def node_beeld(window):
    """Het zichtbare deel van de Shader Editor in view-coördinaten (x0, y0, x1, y1), of None."""
    _, region = shader_editor(window)
    if region is None or region.width < 2 or region.height < 2:
        return None
    x0, y0 = region.view2d.region_to_view(0, 0)
    x1, y1 = region.view2d.region_to_view(region.width, region.height)
    return (x0, y0, x1, y1)


def beeld_passend(window, welke):
    """Laat de Shader Editor ("shader") of UV Editor ("uv") alles passend zien, als die er zijn."""
    for area in window.screen.areas:
        soort = "shader" if area.ui_type in NODE_EDITORS else {"UV": "uv"}.get(area.ui_type)
        if soort not in welke:
            continue
        region = next((r for r in area.regions if r.type == 'WINDOW'), None)
        if region is None or region.width < 2:
            continue
        with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
            try:
                if soort == "uv":
                    bpy.ops.image.view_all(fit_view=True)
                elif bpy.ops.node.view_all.poll():
                    bpy.ops.node.view_all()
            except RuntimeError:  # bijv. nog geen boom of afbeelding: dan valt er niets passend te zetten
                pass


def uv_beeld(window):
    """Zoom van de UV Editor (x, y), of None. Schuiven is hier niet uit te lezen; zoomen wel."""
    for area in window.screen.areas:
        if area.ui_type == 'UV':
            return tuple(area.spaces.active.zoom)
    return None


def viewport(window):
    """(area, region, space) van de 3D-viewport in dit venster, of (None, None, None)."""
    for area in window.screen.areas:
        if area.type == 'VIEW_3D':
            for region in area.regions:
                if region.type == 'WINDOW':
                    return area, region, area.spaces.active
    return None, None, None
