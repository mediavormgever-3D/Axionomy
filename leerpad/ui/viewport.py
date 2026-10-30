# SPDX-License-Identifier: GPL-3.0-or-later
"""Gefilterde onderdelen van de 3D-viewport: header, Toolbar en het Add-menu (§2.4).

- De header (`VIEW3D_HT_header`) krijgt een andere draw() die alleen ontgrendelde elementen
  tekent. De klasse zelf blijft geregistreerd: add-ons als Cycles hangen er bij het starten iets
  aan (`VIEW3D_HT_header.append`), en dat mislukte toen de klasse weg was (gemeten).
- De Toolbar toont alleen ontgrendeld gereedschap: `VIEW3D_PT_tools_active.tools_from_context`
  krijgt een filter.
- Een menu met ontgrendelde items (bijv. het Add-menu, Shift+A) tekent alleen die items.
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
    if "orientatie" in elementen:
        slot = context.scene.transform_orientation_slots[0]
        layout.row(align=True).prop_with_popover(slot, "type", text="", panel="VIEW3D_PT_transform_orientations")
    if "pivot" in elementen:
        layout.prop(tool_settings, "transform_pivot_point", text="", icon_only=True)
    layout.separator_spacer()


def _tools_gefilterd(context, mode=None):
    toegestaan = _interface().gereedschappen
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
        layout.operator_context = 'EXEC_REGION_WIN'  # zoals Blender: meteen op de 3D Cursor
        items = _interface().menu.get(menunaam, [])
        if not items:
            layout.label(text="(nog leeg)")
        for item in items:
            layout.operator(item["operator"], text=item["tekst"], icon=item.get("icoon", 'NONE'))
    return draw


GEFILTERDE_MENUS = ("VIEW3D_MT_add",)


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
