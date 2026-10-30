# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H19–H23: inset, bevel, normalen, modifiers en spiegelen (met de mok als fase-project).

Begint met de voortgang na H18. Knoppen in de Properties-editor (tab, Add Modifier, Levels) zijn
niet betrouwbaar aan te wijzen; menu's worden waar mogelijk geopend en doorzocht door te typen,
met een terugval op dezelfde operator. Wat er gebeurde, staat in de naam van de controle.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def klik_punt(wereld, shift=False):
    plek = h.scherm(Vector(wereld))
    if shift:
        h.toets('LEFTMOUSE', shift=True, plek=plek)
    else:
        h.klik(*plek)
    yield 0.3


def naar_edit(naam="Cube"):
    o = obj(naam)
    if o.mode == 'EDIT':
        return
    if bpy.context.view_layer.objects.active is not None and bpy.context.view_layer.objects.active.mode == 'EDIT':
        h.muis(*h.midden())
        h.druk('TAB')
        yield 0.4
    yield from h.klik_object(naam)
    h.muis(*h.midden())
    h.druk('TAB')
    yield 0.5


def naar_object():
    actief = bpy.context.view_layer.objects.active
    if actief is not None and actief.mode == 'EDIT':
        h.muis(*h.midden())
        h.druk('TAB')
        yield 0.5


def vlakken(naam="Cube"):
    o = obj(naam)
    if o.mode == 'EDIT':
        return len(bmesh.from_edit_mesh(o.data).faces)
    return len(o.data.polygons)


def bevel(rand, segmenten=1, breedte="0.2"):
    if rand is not None:
        yield from klik_punt(rand)
    h.muis(*h.midden())
    h.druk('B', ctrl=True)
    yield 0.2
    x, y = h.midden()
    h.muis(x + 40, y)
    yield 0.2
    for _ in range(segmenten - 1):
        h._event('WHEELUPMOUSE', 'PRESS', x + 40, y)
        yield 0.1
    yield from h.typ(breedte)
    h.druk('RET')
    yield 0.4


def menu_of(openen, zoekterm, gelukt, terugval):
    """Een menu openen, `zoekterm` typen en Enter; lukt dat niet, dan de terugval. Geeft 'menu' of 'terugval'."""
    openen()
    yield 0.5
    yield from h.typ_tekst(zoekterm)
    yield 0.3
    h.druk('RET')
    yield 0.6
    if gelukt():
        return "menu"
    h.druk('ESC')
    yield 0.2
    terugval()
    yield 0.4
    return "terugval"


def modifier_toevoegen(soort, zoekterm):
    def openen():
        h.muis(*h.midden())
        h.operator_in('PROPERTIES', bpy.ops.wm.call_menu, 'INVOKE_DEFAULT', name="OBJECT_MT_modifier_add")
    return (yield from menu_of(openen, zoekterm,
                               lambda: any(m.type == soort for m in bpy.context.view_layer.objects.active.modifiers),
                               lambda: h.operator_in('PROPERTIES', bpy.ops.object.modifier_add, type=soort)))


def shade_smooth():
    def openen():
        h.muis(*h.midden())
        h.druk('RIGHTMOUSE')
    actief = bpy.context.view_layer.objects.active
    return (yield from menu_of(openen, "smooth", lambda: all(p.use_smooth for p in actief.data.polygons),
                               lambda: h.operator_in('VIEW_3D', bpy.ops.object.shade_smooth)))


def h19():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("inset", "h19-insetten")
    h.check("Demo ▸ Inset", ok)
    h.audit("H19 inset")
    yield from naar_edit()
    h.druk('THREE')
    yield 0.2
    yield from klik_punt((0, 0, 2))
    yield from h.g_typ('I', None, "0.2")
    ok = yield from h.wacht_op_stap("naar-binnen")
    h.check("I 0.2 op het bovenvlak ▸ Naar binnen", ok, vlakken())
    yield from h.g_typ('E', None, "-1")
    ok = yield from h.wacht_op_stap("eindopdracht", "h19-insetten")
    h.check("E -1 (holte) ▸ Eindopdracht", ok)
    yield from naar_edit()
    h.druk('THREE')
    yield 0.2
    yield from klik_punt((0, 0, 2))
    yield from h.g_typ('I', None, "0.1")
    yield from h.g_typ('E', None, "-1.8")
    ok = yield from h.wacht_op_stap("terugblik", "h19-insetten")
    h.check("Diepe bak ▸ Terugblik", ok, vlakken())
    yield 0.4
    h.schermafdruk("h19_bak")
    yield from naar_object()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h20-bevelen", 15)
    h.check("H19 klaar ▸ H20", ok)


def h20():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("bevel", "h20-bevelen")
    h.check("Demo ▸ Bevel", ok)
    h.audit("H20 bevel")
    yield from naar_edit()
    h.druk('TWO')
    yield 0.2
    yield from bevel((0, -1, 2))
    ok = yield from h.wacht_op_stap("segmenten")
    h.check("Ctrl+B op een rand ▸ Segmenten", ok, vlakken())
    yield from bevel((1, 0, 2), segmenten=3)
    ok = yield from h.wacht_op_stap("alles")
    h.check("Ctrl+B met scrollwiel ▸ Select All", ok, vlakken())
    h.muis(*h.midden())
    h.druk('A')
    ok = yield from h.wacht_op_stap("eindopdracht", "h20-bevelen")
    h.check("A ▸ Eindopdracht", ok)
    yield from naar_edit()
    h.druk('A')
    yield 0.2
    yield from bevel(None, segmenten=3, breedte="0.15")
    ok = yield from h.wacht_op_stap("terugblik", "h20-bevelen")
    h.check("Dobbelsteen met ronde randen ▸ Terugblik", ok, vlakken())
    yield 0.4
    h.schermafdruk("h20_dobbelsteen")
    yield from naar_object()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h21-normalen", 15)
    h.check("H20 klaar ▸ H21", ok)


def h21():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("kleuren", "h21-normalen")
    _, _, space = h.viewport()
    h.check("Demo ▸ Face Orientation aan", ok and space.overlay.show_face_orientation)
    yield 0.4
    h.schermafdruk("h21_rood_blauw")
    cx, cy = h.midden()
    yield from h.sleep((cx - 350, cy), (cx + 350, cy))
    ok = yield from h.wacht_op_stap("rechtzetten")
    h.check("Rondgekeken ▸ Rechtzetten", ok)
    h.op("beginbeeld")
    yield 0.3
    yield from naar_edit("Cube")
    h.druk('A')
    yield 0.2
    h.druk('N', shift=True)
    ok = yield from h.wacht_op_stap("eindopdracht", "h21-normalen")
    h.check("A, Shift+N op de kubus ▸ Eindopdracht", ok)
    yield from naar_object()
    yield from naar_edit("Cylinder")
    h.druk('A')
    yield 0.2
    h.druk('N', shift=True)
    ok = yield from h.wacht_op_stap("terugblik", "h21-normalen")
    h.check("Cilinder rechtgezet ▸ Terugblik", ok)
    yield from naar_object()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h22-modifiers", 15)
    h.check("H21 klaar ▸ H22; Face Orientation weer uit", ok and not space.overlay.show_face_orientation)


def h22():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("tab", "h22-modifiers")
    h.check("Demo ▸ Modifier-tab", ok)
    h.audit("H22 tab")
    yield from h.klik_object("Cube")
    area, _ = h.editor('PROPERTIES')
    h.check("Tabs: Object en Modifiers", area.spaces.active.show_properties_modifiers and area.spaces.active.show_properties_object)
    area.spaces.active.context = 'MODIFIER'
    ok = yield from h.wacht_op_stap("subsurf")
    h.check("Modifier-tab gekozen (direct gezet, als klik) ▸ Subdivision Surface", ok)
    hoe = yield from modifier_toevoegen('SUBSURF', "subdiv")
    ok = yield from h.wacht_op_stap("levels")
    h.check(f"Add Modifier ▸ Subdivision Surface ({hoe}) ▸ Levels", ok)
    yield 0.4
    h.schermafdruk("h22_subsurf")
    next(md for md in obj("Cube").modifiers if md.type == 'SUBSURF').levels = 3
    ok = yield from h.wacht_op_stap("glad")
    h.check("Levels 3 (direct gezet, als intypen) ▸ Glad", ok)
    hoe = yield from shade_smooth()
    ok = yield from h.wacht_op_stap("eindopdracht", "h22-modifiers")
    h.check(f"Rechtsklik ▸ Shade Smooth ({hoe}) ▸ Eindopdracht", ok)
    yield from h.klik_object("Cube")
    yield from modifier_toevoegen('SUBSURF', "subdiv")
    next(md for md in obj("Cube").modifiers if md.type == 'SUBSURF').levels = 2
    yield from shade_smooth()
    yield from naar_edit()
    h.druk('A')
    yield 0.2
    yield from h.g_typ('S', 'Z', "0.4")
    yield from naar_object()
    ok = yield from h.wacht_op_stap("terugblik", "h22-modifiers")
    h.check("Zacht, plat kussen ▸ Terugblik", ok)
    yield 0.4
    h.schermafdruk("h22_kussen")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h23-spiegelen", 15)
    h.check("H22 klaar ▸ H23", ok)


def h23():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("mirror", "h23-spiegelen")
    h.check("Demo ▸ Mirror", ok)
    h.audit("H23 mirror")
    yield from h.klik_object("Cube")
    h.editor('PROPERTIES')[0].spaces.active.context = 'MODIFIER'
    hoe = yield from modifier_toevoegen('MIRROR', "mirror")
    ok = yield from h.wacht_op_stap("symmetrie")
    h.check(f"Add Modifier ▸ Mirror ({hoe}) ▸ Symmetrie", ok)
    yield from naar_edit()
    h.druk('A')
    yield 0.2
    yield from h.g_typ('G', 'X', "1.5")
    ok = yield from h.wacht_op_stap("eindopdracht", "h23-spiegelen")
    h.check("G X 1.5 met Mirror ▸ Fase-project mok", ok)
    yield 0.4
    h.schermafdruk("h23_spiegel")
    yield from naar_object()
    yield from naar_edit("Mug")
    h.druk('THREE')
    yield 0.2
    yield from klik_punt((5, 0, 2))
    yield from h.g_typ('I', None, "0.15")
    yield from h.g_typ('E', None, "-1.6")
    yield from naar_object()
    yield from h.klik_object("Mug")
    yield from modifier_toevoegen('SUBSURF', "subdiv")
    yield from shade_smooth()
    ok = yield from h.wacht_op_stap("terugblik", "h23-spiegelen")
    h.check("Holle, gladde mok ▸ Terugblik", ok, [md.type for md in obj("Mug").modifiers])
    yield 0.4
    h.schermafdruk("h23_mok")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 23, 15)
    h.check("H23 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*.png"))
    h.check("Voortgangskaart H23 gemaakt", any("H23" in k for k in kaarten), kaarten)


HOOFDSTUKKEN = {"h19-insetten": h19, "h20-bevelen": h20, "h21-normalen": h21,
                "h22-modifiers": h22, "h23-spiegelen": h23}


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    begonnen = False
    for les_id, hoofdstuk in HOOFDSTUKKEN.items():
        begonnen = begonnen or m.les["id"] == les_id
        if begonnen:
            yield from hoofdstuk()


h.draai(test)
