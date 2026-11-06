# SPDX-License-Identifier: GPL-3.0-or-later
"""Gefilterde onderdelen van de 3D-viewport: header, Toolbar en het Add-menu (§2.4).

- De header (`VIEW3D_HT_header`) krijgt een andere draw() die alleen ontgrendelde elementen
  tekent. De klasse zelf blijft geregistreerd: add-ons als Cycles hangen er bij het starten iets
  aan (`VIEW3D_HT_header.append`), en dat mislukte toen de klasse weg was (gemeten).
- De Toolbar toont alleen ontgrendeld gereedschap: `VIEW3D_PT_tools_active.tools_from_context`
  krijgt een filter.
- Een menu met ontgrendelde items (bijv. het Add-menu, Shift+A) tekent alleen die items. Ook het
  Add-menu van de Shader Editor (`NODE_MT_add`): plat, zonder Blenders submenu's.
Alles wordt bij unregister teruggezet.
"""

import bpy

_header_draw_origineel = None
_tools_origineel = None
_menu_origineel = {}   # menunaam → oorspronkelijke draw


def _interface():
    from ..engine.motor import M
    return M.interface


def _header_draw(self, context):
    elementen = _interface().header
    layout = self.layout
    tool_settings = context.tool_settings
    obj = context.active_object
    if "modus" in elementen:
        # Twee knoppen in plaats van Blenders modusmenu: dat menu toont ook Sculpt, Paint enz.
        rij = layout.row(align=True)
        if obj is not None and obj.type in {'MESH', 'ARMATURE', 'CURVE'}:
            modus = obj.mode
            rij.operator("object.mode_set", text="Object Mode", icon='OBJECT_DATAMODE', depress=modus == 'OBJECT').mode = 'OBJECT'
            rij.operator("object.mode_set", text="Edit Mode", icon='EDITMODE_HLT', depress=modus == 'EDIT').mode = 'EDIT'
            if obj.type == 'ARMATURE':
                rij.operator("object.mode_set", text="Pose Mode", icon='POSE_HLT', depress=modus == 'POSE').mode = 'POSE'
            if obj.type == 'MESH' and "sculpt" in elementen:
                rij.operator("object.mode_set", text="Sculpt Mode", icon='SCULPTMODE_HLT', depress=modus == 'SCULPT').mode = 'SCULPT'
        else:
            # Zonder actieve mesh kent object.mode_set alleen OBJECT; dan tonen we de knoppen grijs.
            rij.enabled = False
            rij.label(text="Object Mode", icon='OBJECT_DATAMODE')
            rij.label(text="Edit Mode", icon='EDITMODE_HLT')
    if "selectiemodus" in elementen and context.mode == 'EDIT_MESH':
        rij = layout.row(align=True)
        for i, (soort, icoon) in enumerate((('VERT', 'VERTEXSEL'), ('EDGE', 'EDGESEL'), ('FACE', 'FACESEL'))):
            rij.operator("mesh.select_mode", text="", icon=icoon, depress=tool_settings.mesh_select_mode[i]).type = soort
    # Zoals in Blender: orientatie en pivot staan in het midden van de header, niet direct
    # naast de modusknoppen (issue #9). Zo staat een knop meteen op de plek waar hij later blijft.
    layout.separator_spacer()
    if "orientatie" in elementen:
        slot = context.scene.transform_orientation_slots[0]
        layout.row(align=True).prop_with_popover(slot, "type", text="", panel="VIEW3D_PT_transform_orientations")
    if "pivot" in elementen:
        layout.prop(tool_settings, "transform_pivot_point", text="", icon_only=True)
    layout.separator_spacer()
    if "shading" in elementen:
        layout.prop(context.space_data.shading, "type", text="", expand=True)
    if "xray" in elementen:
        layout.prop(context.space_data.shading, "show_xray", text="", icon='XRAY')


def _tools_gefilterd(context, mode=None):
    toegestaan = _interface().gereedschappen
    if (mode or context.mode) == 'SCULPT':
        # Alleen de kwast. Hij moet erin staan: Blender start een tool via deze lijst, en zonder tool
        # weigert sculpt.brush_stroke elke streek (gemeten: poll False, D-64).
        toegestaan = {"builtin.brush"}
    vorige_scheiding = True
    from bl_ui.space_toolsystem_toolbar import VIEW3D_PT_tools_active
    for item in _tools_origineel.__get__(None, VIEW3D_PT_tools_active)(context, mode=mode):
        if item is None:
            if not vorige_scheiding:
                yield None
                vorige_scheiding = True
            continue
        if type(item) is tuple:
            deel = tuple(tool for tool in item if tool is not None and tool.idname in toegestaan)
            if deel:
                yield deel if len(deel) > 1 else deel[0]
                vorige_scheiding = False
        elif getattr(item, "idname", None) in toegestaan:
            yield item
            vorige_scheiding = False


def _maak_menu_draw(menunaam):
    def draw(self, context):
        layout = self.layout
        # Zoals Blender: in de viewport meteen op de 3D Cursor, in de Shader Editor aan de muis.
        layout.operator_context = _MENU_CONTEXT.get(menunaam, 'EXEC_REGION_WIN')
        items = _interface().menu.get(menunaam, [])
        if menunaam == "NODE_MT_add":  # dit menu is er voor elke soort node-editor; `boom` zegt voor welke
            items = [i for i in items if i.get("boom", "ShaderNodeTree") == context.space_data.tree_type]
        if not items:
            layout.label(text="(nog leeg)")
        for item in items:
            op = layout.operator(item["operator"], text=item["tekst"], icon=item.get("icoon", 'NONE'))
            for naam, waarde in (item.get("eigenschappen") or {}).items():  # bijv. type: SUBSURF
                setattr(op, naam, waarde)
            if item.get("in_textures"):  # de bestandskiezer begint meteen in de goede map
                from .. import platform
                op.directory = str(platform.texturemap())
    return draw


GEFILTERDE_MENUS = ("VIEW3D_MT_add", "OBJECT_MT_modifier_add", "VIEW3D_MT_object_context_menu", "NODE_MT_add",
                    "VIEW3D_MT_uv_map", "SEQUENCER_MT_add")
_MENU_CONTEXT = {"NODE_MT_add": 'INVOKE_REGION_WIN', "SEQUENCER_MT_add": 'INVOKE_REGION_WIN'}


def register():
    global _header_draw_origineel, _tools_origineel
    from bl_ui.space_toolsystem_toolbar import VIEW3D_PT_tools_active
    _header_draw_origineel = bpy.types.VIEW3D_HT_header.draw
    bpy.types.VIEW3D_HT_header.draw = _header_draw
    # De classmethod zelf bewaren (niet de gebonden methode), zodat unregister hem precies terugzet.
    _tools_origineel = VIEW3D_PT_tools_active.__dict__["tools_from_context"]
    VIEW3D_PT_tools_active.tools_from_context = classmethod(lambda cls, context, mode=None: _tools_gefilterd(context, mode))
    for menunaam in GEFILTERDE_MENUS:
        menu = getattr(bpy.types, menunaam)
        _menu_origineel[menunaam] = menu.draw
        menu.draw = _maak_menu_draw(menunaam)


def unregister():
    global _header_draw_origineel, _tools_origineel
    from bl_ui.space_toolsystem_toolbar import VIEW3D_PT_tools_active
    for menunaam, draw in _menu_origineel.items():
        getattr(bpy.types, menunaam).draw = draw
    _menu_origineel.clear()
    if _tools_origineel is not None:
        VIEW3D_PT_tools_active.tools_from_context = _tools_origineel
        _tools_origineel = None
    if _header_draw_origineel is not None:
        bpy.types.VIEW3D_HT_header.draw = _header_draw_origineel
        _header_draw_origineel = None
