# SPDX-License-Identifier: GPL-3.0-or-later
"""De uitgeklede Blender-interface: welke editors er zijn en wat erin te zien is.

Indeling: Blenders eigen Layout-werkruimte zonder de Outliner. Links de 3D-viewport (door de camera),
rechts de Properties-editor met alleen de tabs van deze scène, onderin de Timeline.

Zelfde technieken als de lesmotor (leerpad/engine/onthulling.py en leerpad/ui/eigenschappen.py):
- altijd `window` in de context, nooit `area`, bij het tonen en verbergen van regio's;
- alleen schrijven als de waarde verschilt;
- Blenders eigen panels in de Properties-editor krijgen een poll() die False geeft, zodat alleen
  onze panels te zien zijn. Bij unregister gaat alles terug.
"""

import bpy

from . import instellingen

TABS = {
    'TOOL': "show_properties_tool", 'RENDER': "show_properties_render", 'OUTPUT': "show_properties_output",
    'VIEW_LAYER': "show_properties_view_layer", 'SCENE': "show_properties_scene", 'WORLD': "show_properties_world",
    'COLLECTION': "show_properties_collection", 'OBJECT': "show_properties_object",
    'CONSTRAINT': "show_properties_constraints", 'MODIFIER': "show_properties_modifiers", 'DATA': "show_properties_data",
    'BONE': "show_properties_bone", 'BONE_CONSTRAINT': "show_properties_bone_constraints",
    'MATERIAL': "show_properties_material", 'TEXTURE': "show_properties_texture",
    'PARTICLES': "show_properties_particles", 'PHYSICS': "show_properties_physics",
    'SHADERFX': "show_properties_effects",
}


def _zet(data, naam, waarde):
    if hasattr(data, naam) and getattr(data, naam) != waarde:
        setattr(data, naam, waarde)


def zet_voorkeuren():
    prefs = bpy.context.preferences
    prefs.use_preferences_save = False
    v = prefs.view
    v.show_splash = False
    v.use_save_prompt = False
    v.show_navigate_ui = True       # zoom- en camera-knopjes bij de navigatie-gizmo: werkt met alleen de linkermuisknop
    v.render_display_type = 'WINDOW'
    v.show_tooltips = True
    v.show_tooltips_python = False
    v.ui_scale = instellingen.UI_SCHAAL
    prefs.apps.show_corner_split = False
    prefs.apps.show_edge_resize = False
    prefs.apps.show_regions_visibility_toggle = False
    prefs.filepaths.use_auto_save_temporary_files = False
    prefs.edit.use_global_undo = True


# --- indeling ------------------------------------------------------------------------------

def viewport_area(window):
    return next((a for a in window.screen.areas if a.type == 'VIEW_3D'), None)


def _area(window, soort, ui_type=None):
    for a in window.screen.areas:
        if a.type == soort and (ui_type is None or a.ui_type == ui_type):
            return a
    return None


def _sluit(window, area):
    with bpy.context.temp_override(window=window, screen=window.screen, area=area):
        if bpy.ops.screen.area_close.poll():
            bpy.ops.screen.area_close()


def maak_indeling(window):
    """Fabrieksindeling (Layout): Outliner weg; zorg dat er een Properties-editor en een Timeline zijn."""
    screen = window.screen
    for _ in range(6):
        weg = [a for a in screen.areas if a.type not in {'VIEW_3D', 'PROPERTIES', 'DOPESHEET_EDITOR'}]
        if not weg:
            break
        _sluit(window, weg[0])
    if _area(window, 'DOPESHEET_EDITOR') is None:
        v = viewport_area(window)
        bestaand = {a.as_pointer() for a in screen.areas}
        with bpy.context.temp_override(window=window, screen=screen, area=v):
            bpy.ops.screen.area_split(direction='HORIZONTAL', factor=0.18)
        nieuw = next(a for a in screen.areas if a.as_pointer() not in bestaand)
        nieuw.type = 'DOPESHEET_EDITOR'
    t = _area(window, 'DOPESHEET_EDITOR')
    if t is not None and t.ui_type != 'TIMELINE':
        t.ui_type = 'TIMELINE'
    _breedte_properties(window)


def _breedte_properties(window):
    """De Properties-editor breder dan Blenders standaard, zodat namen als 'Vertex Mass' passen."""
    p = _area(window, 'PROPERTIES')
    if p is None:
        return
    schaal = getattr(bpy.context.preferences.system, "dpi", 72) / 72.0
    doel = min(round(380 * schaal), window.width // 3)
    if p.width >= doel - 4:
        return
    apps = bpy.context.preferences.apps
    vergrendeld = apps.show_edge_resize
    apps.show_edge_resize = True   # met randen verslepen uit weigert ook area_move (gemeten)
    with bpy.context.temp_override(window=window, screen=window.screen):
        try:
            bpy.ops.screen.area_move(x=p.x, y=p.y + p.height // 2, delta=p.width - doel)
        except RuntimeError:
            pass
    apps.show_edge_resize = vergrendeld


def richt_in(window, scene_def, sc):
    """De interface voor een scène (of de lobby als scene_def None is)."""
    maak_indeling(window)
    screen = window.screen
    lobby = scene_def is None
    with bpy.context.temp_override(window=window, screen=screen):
        _zet(screen, "show_statusbar", False)
        for area in screen.areas:
            space = area.spaces.active
            if area.type == 'VIEW_3D':
                _zet(area, "show_menus", False)
                _zet(space, "show_region_header", not lobby)
                for naam in ("show_region_toolbar", "show_region_ui", "show_region_tool_header", "show_region_hud",
                             "show_region_asset_shelf"):
                    _zet(space, naam, False)
                _zet(space, "show_gizmo", not lobby)
                _zet(space, "show_gizmo_navigate", True)
                for naam in ("show_gizmo_tool", "show_gizmo_context", "show_gizmo_object_translate",
                             "show_gizmo_object_rotate", "show_gizmo_object_scale", "show_gizmo_camera_lens",
                             "show_gizmo_camera_dof_distance", "show_gizmo_light_size", "show_gizmo_light_look_at",
                             "show_gizmo_empty_image", "show_gizmo_empty_force_field", "show_gizmo_modifier"):
                    _zet(space, naam, False)
                ov = space.overlay
                _zet(ov, "show_overlays", True)
                _zet(ov, "show_floor", False)
                for naam in ("show_axis_x", "show_axis_y", "show_axis_z", "show_cursor", "show_text", "show_stats",
                             "show_extras", "show_relationship_lines", "show_outline_selected", "show_object_origins",
                             "show_bones", "show_motion_paths", "show_annotation"):
                    _zet(ov, naam, False)
                sh = space.shading
                _zet(sh, "type", 'RENDERED' if not lobby else 'SOLID')
                if lobby:
                    _zet(sh, "background_type", 'VIEWPORT')
                    sh.background_color = (0.02, 0.015, 0.05)
                if not lobby:
                    _camera_beeld(window, area)
                area.tag_redraw()
            elif area.type == 'PROPERTIES':
                _zet(space, "show_region_header", False)
                for tab, eigenschap in TABS.items():
                    _zet(space, eigenschap, (not lobby) and tab in scene_def.TABS)
                if not lobby:
                    doel = _pin_doel(scene_def, sc)
                    if doel is not None:
                        space.pin_id = doel
                        _zet(space, "use_pin_id", True)
                    zet_tab(window, sorted(scene_def.TABS)[0] if not getattr(scene_def, "EERSTE_TAB", None)
                            else scene_def.EERSTE_TAB)
                area.tag_redraw()
            elif area.type == 'DOPESHEET_EDITOR':
                _zet(space, "show_region_header", not lobby)
                for naam in ("show_region_ui", "show_region_channels", "show_region_footer", "show_region_hud"):
                    _zet(space, naam, False)
                if not lobby:
                    _tijdlijn_passend(window, area)
                area.tag_redraw()


def _pin_doel(scene_def, sc):
    if scene_def.PIN == "naam":
        return scene_def.instellingen(sc).naam_obj
    return scene_def.pin_object(sc)


def zet_tab(window, tab):
    for area in window.screen.areas:
        if area.type == 'PROPERTIES':
            space = area.spaces.active
            eigenschap = TABS.get(tab)
            if eigenschap and getattr(space, eigenschap, False) and space.context != tab:
                try:
                    space.context = tab
                except TypeError:  # tab nu niet beschikbaar
                    pass
            area.tag_redraw()


def _camera_beeld(window, area):
    """Door de camera kijken, passend in de viewport. Nog een keer na het eerste tekenen: dan kloppen de maten."""
    space = area.spaces.active
    rv3d = space.region_3d
    if rv3d.view_perspective != 'CAMERA':
        rv3d.view_perspective = 'CAMERA'
    region = next((r for r in area.regions if r.type == 'WINDOW'), None)

    def passend():
        try:
            with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
                bpy.ops.view3d.view_center_camera()
        except (RuntimeError, ReferenceError, TypeError):
            pass
        return None
    passend()
    bpy.app.timers.register(passend, first_interval=0.15)


def camera_beeld(window):
    area = viewport_area(window)
    if area is not None:
        _camera_beeld(window, area)


def _tijdlijn_passend(window, area):
    region = next((r for r in area.regions if r.type == 'WINDOW'), None)

    def passend():
        try:
            with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
                bpy.ops.action.view_all()
        except (RuntimeError, ReferenceError, TypeError):
            pass
        return None
    bpy.app.timers.register(passend, first_interval=0.15)


# --- Properties-editor: alleen onze panels -------------------------------------------------

_gepatcht = []


def _alle_panels(basis=bpy.types.Panel):
    for klasse in basis.__subclasses__():
        yield klasse
        yield from _alle_panels(klasse)


def _diepte(klasse, op_naam):
    diepte, ouder = 0, getattr(klasse, "bl_parent_id", "")
    while ouder and ouder in op_naam and diepte < 10:
        diepte += 1
        ouder = getattr(op_naam[ouder], "bl_parent_id", "")
    return diepte


def _nooit(cls, context):
    return False


def filter_panels():
    """Alle Blender-panels in de Properties-editor verbergen (opnieuw registreren met een poll die False geeft).

    Blender roept poll() alleen aan als die er al was bij het registreren (rna_ui.cc), daarom
    opnieuw registreren in plaats van alleen poll vervangen. Zie ook leerpad/ui/eigenschappen.py.
    """
    if _gepatcht:
        return
    # Alleen de panels in het hoofdgebied: de tabs links zijn ook een panel (navigation bar).
    doelen = {k.__name__: k for k in _alle_panels()
              if getattr(k, "bl_space_type", "") == 'PROPERTIES' and getattr(k, "bl_region_type", "") == 'WINDOW'
              and not k.__name__.startswith("COMICCON_") and getattr(k, "is_registered", False)}
    volgorde = sorted(doelen.values(), key=lambda k: _diepte(k, doelen))
    for klasse in reversed(volgorde):
        bpy.utils.unregister_class(klasse)
    for klasse in volgorde:
        _gepatcht.append((klasse, klasse.__dict__.get("poll")))
        klasse.poll = classmethod(_nooit)
        bpy.utils.register_class(klasse)


def herstel_panels():
    for klasse, _ in reversed(_gepatcht):
        if klasse.is_registered:
            bpy.utils.unregister_class(klasse)
    for klasse, oud in _gepatcht:
        if oud is None:
            del klasse.poll
        else:
            klasse.poll = oud
        bpy.utils.register_class(klasse)
    _gepatcht.clear()
