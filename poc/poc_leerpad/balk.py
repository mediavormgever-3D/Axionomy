# SPDX-License-Identifier: GPL-3.0-or-later
"""De leerpadbalk: vervangt de inhoud van Blenders Topbar (D-05)."""

import bpy

from . import stappen

_topbar_origineel = None
_ga_naar = None


class LEERPAD_HT_balk(bpy.types.Header):
    bl_space_type = 'TOPBAR'

    def draw(self, context):
        # De Topbar heeft een linker- en een rechterregio; rechts tonen we niets.
        if context.region.alignment == 'RIGHT':
            return
        layout = self.layout
        layout.label(text="Leerpad · proof of concept")
        layout.separator(type='LINE')
        layout.label(text=stappen.STAPPEN[stappen.toestand["stap"]]["titel"])
        row = layout.row(align=True)
        row.operator("leerpad.poc_terug", text="Terug", icon='TRIA_LEFT')
        row.operator("leerpad.poc_volgende", text="Ontgrendel volgende stap", icon='TRIA_RIGHT')


class LEERPAD_OT_poc_volgende(bpy.types.Operator):
    bl_idname = "leerpad.poc_volgende"
    bl_label = "Volgende stap"
    bl_description = "Ontgrendel de volgende stap (alleen voor de proof of concept)"

    @classmethod
    def poll(cls, context):
        return stappen.toestand["stap"] < len(stappen.STAPPEN) - 1

    def execute(self, context):
        _ga_naar(stappen.toestand["stap"] + 1)
        return {'FINISHED'}


class LEERPAD_OT_poc_terug(bpy.types.Operator):
    bl_idname = "leerpad.poc_terug"
    bl_label = "Vorige stap"
    bl_description = "Vergrendel weer naar de vorige stap (alleen voor de proof of concept)"

    @classmethod
    def poll(cls, context):
        return stappen.toestand["stap"] > 0

    def execute(self, context):
        _ga_naar(stappen.toestand["stap"] - 1)
        return {'FINISHED'}


_klassen = (LEERPAD_HT_balk, LEERPAD_OT_poc_volgende, LEERPAD_OT_poc_terug)


def ververs():
    """Laat de Topbar opnieuw tekenen.

    De Topbar is een 'globaal' gebied en zit niet in `screen.areas`, dus `tag_redraw()` kan
    niet. Hij luistert wel naar workspace-meldingen (`NC_WORKSPACE`); een workspace-eigenschap
    op dezelfde waarde zetten stuurt die melding zonder iets te veranderen.
    """
    for window in bpy.context.window_manager.windows:
        workspace = window.workspace
        workspace.use_pin_scene = workspace.use_pin_scene


def register(ga_naar):
    global _topbar_origineel, _ga_naar
    _ga_naar = ga_naar
    _topbar_origineel = bpy.types.TOPBAR_HT_upper_bar
    bpy.utils.unregister_class(_topbar_origineel)
    for cls in _klassen:
        bpy.utils.register_class(cls)


def unregister():
    global _topbar_origineel
    for cls in reversed(_klassen):
        bpy.utils.unregister_class(cls)
    if _topbar_origineel is not None:
        bpy.utils.register_class(_topbar_origineel)
        _topbar_origineel = None
