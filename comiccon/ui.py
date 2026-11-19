# SPDX-License-Identifier: GPL-3.0-or-later
"""Knoppen en balken: de bovenbalk (in plaats van Blenders Topbar), de headers van viewport en
Timeline, het Render-panel en de operators die de kern aanroepen."""

import bpy

from . import NAAM, instellingen

_origineel = {}
_keymaps = []


def _kern():
    from . import kern
    return kern


def _render():
    from . import render
    return render


def ververs():
    for w in bpy.context.window_manager.windows:
        for area in w.screen.areas:
            if area.type in {'TOPBAR', 'PROPERTIES', 'DOPESHEET_EDITOR', 'VIEW_3D'}:
                area.tag_redraw()


# --- operators -----------------------------------------------------------------------------

class COMICCON_OT_naam(bpy.types.Operator):
    bl_idname = "comiccon.naam"
    bl_label = "Hoe heet je?"
    bl_description = "Typ je naam: die komt in alle scènes"

    naam: bpy.props.StringProperty(name="Naam", maxlen=instellingen.MAX_NAAM)

    def invoke(self, context, event):
        self.naam = ""
        return context.window_manager.invoke_props_dialog(self, width=520, title="Welkom! Hoe heet je?",
                                                          confirm_text="Start!")

    def draw(self, context):
        layout = self.layout
        layout.label(text="Typ je naam en klik op Start! Je naam komt in 3D in beeld.")
        rij = layout.row()
        rij.scale_y = 1.8
        rij.activate_init = True   # meteen typen, zonder eerst in het veld te klikken
        rij.prop(self, "naam", text="")
        kol = layout.column()
        kol.enabled = False
        kol.label(text=f"Hooguit {instellingen.MAX_NAAM} tekens. Letters, cijfers, - en ' mogen.")

    def execute(self, context):
        from . import naam as naammod
        if not naammod.schoon(self.naam):
            self.report({'WARNING'}, "Typ eerst je naam")
            _kern().vraag_naam()
            return {'CANCELLED'}
        _kern().start_bezoeker(self.naam)
        return {'FINISHED'}


class COMICCON_OT_scene(bpy.types.Operator):
    bl_idname = "comiccon.scene"
    bl_label = "Scène"
    bl_description = "Ga naar deze scène"

    index: bpy.props.IntProperty()

    @classmethod
    def description(cls, context, properties):
        d = _kern().SCENES[properties.index]
        return f"Scène {d.NUMMER}: {d.UITLEG}"

    def execute(self, context):
        _kern().ga_naar(self.index)
        return {'FINISHED'}


class COMICCON_OT_volgende_stap(bpy.types.Operator):
    bl_idname = "comiccon.volgende_stap"
    bl_label = "Sla over"
    bl_description = "Deze stap overslaan en naar de volgende"

    def execute(self, context):
        _kern().volgende_stap(handmatig=True)
        return {'FINISHED'}


class COMICCON_OT_render(bpy.types.Operator):
    bl_idname = "comiccon.render"
    bl_label = "Render"
    bl_description = "Maak het eindbeeld: een plaatje, en bij een animatie ook een filmpje"

    @classmethod
    def poll(cls, context):
        k = _kern()
        return k.T.actief is not None and not _render().bezig()

    def execute(self, context):
        k = _kern()
        _render().start(k.T.scene_def(), k.scene_van(k.T.scene_def()))
        return {'FINISHED'}


class COMICCON_OT_volgende_bezoeker(bpy.types.Operator):
    bl_idname = "comiccon.volgende_bezoeker"
    bl_label = "Volgende bezoeker"
    bl_description = "Alles wissen en opnieuw beginnen met een nieuwe naam. Renders blijven bewaard"

    @classmethod
    def poll(cls, context):
        return not _render().bezig()

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event, title="Volgende bezoeker?",
                                                     message="Alles van deze bezoeker gaat weg (de renders blijven bewaard).",
                                                     confirm_text="Ja, opnieuw beginnen", icon='WARNING')

    def execute(self, context):
        _kern().volgende_bezoeker()
        return {'FINISHED'}


class COMICCON_OT_camera(bpy.types.Operator):
    bl_idname = "comiccon.camera"
    bl_label = "Camera"
    bl_description = "Kijk weer door de camera: zo wordt je render"

    def execute(self, context):
        from . import interface
        interface.camera_beeld(context.window)
        return {'FINISHED'}


class COMICCON_OT_open_map(bpy.types.Operator):
    bl_idname = "comiccon.open_map"
    bl_label = "Open map met renders"
    bl_description = "Afbeeldingen\\Axionomy\\Comic Con in Verkenner"

    def execute(self, context):
        from . import paden
        paden.open_map(paden.uitvoermap())
        return {'FINISHED'}


class COMICCON_OT_volledig_scherm(bpy.types.Operator):
    bl_idname = "comiccon.volledig_scherm"
    bl_label = "Volledig scherm aan/uit"

    def execute(self, context):
        bpy.ops.wm.window_fullscreen_toggle()
        return {'FINISHED'}


class COMICCON_MT_beheer(bpy.types.Menu):
    bl_label = "Voor de docent"

    def draw(self, context):
        layout = self.layout
        layout.operator("comiccon.open_map", icon='FILE_FOLDER')
        layout.operator("comiccon.volledig_scherm", icon='FULLSCREEN_ENTER')
        layout.separator()
        layout.operator("wm.quit_blender", text="Afsluiten", icon='QUIT')


# --- bovenbalk -----------------------------------------------------------------------------

def _topbar_draw(self, context):
    k = _kern()
    T = k.T
    layout = self.layout
    if context.region.alignment == 'RIGHT':
        bezig = _render().bezig()
        if T.naam:
            layout.label(text=T.naam, icon='USER')
        if T.actief is not None:
            stap = k.huidige_stap()
            if stap is not None:
                sub = layout.row()
                sub.enabled = not bezig
                sub.operator("comiccon.volgende_stap", text="Sla over", icon='FORWARD')
            sub = layout.row()
            sub.alert = "render" in k.gemarkeerd(context)
            sub.scale_x = 1.3
            d = T.scene_def()
            sub.operator("comiccon.render", text="Render  F12", icon='RENDER_ANIMATION' if d.VIDEO else 'RENDER_STILL')
        sub = layout.row()
        sub.enabled = not bezig
        if T.naam:
            sub.operator("comiccon.volgende_bezoeker", text="Volgende bezoeker", icon='LOOP_BACK')
        else:
            sub.operator("comiccon.naam", text="Start: typ je naam", icon='PLAY')
        layout.menu("COMICCON_MT_beheer", text="", icon='COLLAPSEMENU')
        return

    layout.label(text="Axionomy · Comic Con", icon='BLENDER')
    layout.separator(type='LINE')
    rij = layout.row(align=True)
    rij.enabled = bool(T.naam) and not _render().bezig()
    for i, d in enumerate(k.SCENES):
        sub = rij.row(align=True)
        sub.ui_units_x = max(5.5, 1.5 + 0.55 * len(d.TITEL))
        op = sub.operator("comiccon.scene", text=f"{d.NUMMER}  {d.TITEL}", depress=T.actief == i,
                          icon='CHECKMARK' if _klaar(k, d) else 'NONE')
        op.index = i


def _klaar(k, d):
    v = k.T.voortgang.get(d.ID)
    return v is not None and v.stap >= len(d.STAPPEN)


# --- header van de viewport en de Timeline -------------------------------------------------

def _viewport_header(self, context):
    layout = self.layout
    k = _kern()
    rij = layout.row(align=True)
    rij.enabled = False
    rij.label(text="Object Mode", icon='OBJECT_DATAMODE')
    d = k.T.scene_def()
    if d is not None:
        layout.label(text=f"Scène {d.NUMMER} van {len(k.SCENES)}: {d.UITLEG}")
    layout.separator_spacer()
    rv3d = context.space_data.region_3d
    layout.operator("comiccon.camera", text="Camera", icon='VIEW_CAMERA', depress=rv3d.view_perspective == 'CAMERA')
    layout.prop(context.space_data.shading, "type", text="", expand=True)


def _tijdlijn_header(self, context):
    st = context.space_data
    if st.mode != 'TIMELINE':
        return _origineel["DOPESHEET_HT_header"](self, context)
    layout = self.layout
    scene = context.scene
    layout.label(text="Timeline", icon='TIME')
    layout.separator_spacer()
    rij = layout.row(align=True)
    rij.alert = "play" in _kern().gemarkeerd(context)
    rij.operator("screen.frame_jump", text="", icon='REW').end = False
    if not context.screen.is_animation_playing:
        sub = rij.row(align=True)
        sub.scale_x = 2.0
        sub.operator("screen.animation_play", text="", icon='PLAY')
    else:
        sub = rij.row(align=True)
        sub.scale_x = 2.0
        sub.operator("screen.animation_pause", text="", icon='PAUSE')
    rij.operator("screen.frame_jump", text="", icon='FF').end = True
    layout.separator_spacer()
    rij = layout.row()
    rij.scale_x = 0.9
    rij.prop(scene, "frame_current", text="")
    rij = layout.row(align=True)
    rij.enabled = False
    rij.label(text=f"Start {scene.frame_start}")
    rij.label(text=f"End {scene.frame_end}")


# --- Render-tab (alle scènes) --------------------------------------------------------------

class COMICCON_PT_render(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "render"
    bl_label = "Render"

    @classmethod
    def poll(cls, context):
        return bool(context.scene.get("cc_id"))

    def draw(self, context):
        k = _kern()
        layout = self.layout
        d = k.T.scene_def()
        if d is None:
            return
        sc = context.scene
        r = sc.render
        kol = layout.column(align=True)
        kol.enabled = False
        kol.label(text="Render Engine: Eevee", icon='SHADING_RENDERED')
        breedte = r.resolution_x * r.resolution_percentage // 100
        hoogte = r.resolution_y * r.resolution_percentage // 100
        kol.label(text=f"Resolutie: {breedte} × {hoogte}")
        if d.VIDEO:
            kol.label(text=f"Frames: {sc.frame_start} – {sc.frame_end}  ({(sc.frame_end - sc.frame_start + 1) / r.fps:.0f} seconden)")
        layout.separator()
        rij = layout.row()
        rij.scale_y = 2.0
        rij.alert = "render" in k.gemarkeerd(context)
        rij.operator("comiccon.render", text="Render Animation" if d.VIDEO else "Render Image",
                     icon='RENDER_ANIMATION' if d.VIDEO else 'RENDER_STILL')
        kol = layout.column(align=True)
        kol.scale_y = 0.75
        kol.enabled = False
        if d.VIDEO:
            kol.label(text="Eerst een plaatje van het hoogtepunt,")
            kol.label(text="daarna het filmpje. Dat speelt vanzelf af.")
        else:
            kol.label(text="Je plaatje verschijnt in een nieuw venster.")
        layout.separator()
        layout.operator("comiccon.open_map", icon='FILE_FOLDER')


KLASSEN = (COMICCON_OT_naam, COMICCON_OT_scene, COMICCON_OT_volgende_stap, COMICCON_OT_render,
           COMICCON_OT_volgende_bezoeker, COMICCON_OT_camera, COMICCON_OT_open_map, COMICCON_OT_volledig_scherm,
           COMICCON_MT_beheer, COMICCON_PT_render)


def register():
    for k in KLASSEN:
        bpy.utils.register_class(k)
    for naam, klasse, draw in (("TOPBAR_HT_upper_bar", bpy.types.TOPBAR_HT_upper_bar, _topbar_draw),
                               ("VIEW3D_HT_header", bpy.types.VIEW3D_HT_header, _viewport_header),
                               ("DOPESHEET_HT_header", bpy.types.DOPESHEET_HT_header, _tijdlijn_header)):
        _origineel[naam] = klasse.draw
        klasse.draw = draw
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc is not None:
        km = kc.keymaps.new(name="Window", space_type='EMPTY')
        _keymaps.append((km, km.keymap_items.new("comiccon.render", 'F12', 'PRESS')))


def unregister():
    for km, kmi in _keymaps:
        km.keymap_items.remove(kmi)
    _keymaps.clear()
    for naam, draw in _origineel.items():
        getattr(bpy.types, naam).draw = draw
    _origineel.clear()
    for k in reversed(KLASSEN):
        bpy.utils.unregister_class(k)
