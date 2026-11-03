# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H45–H49: sculpten, retopologie, curves, Boolean en hard-surface.

Begint met de voortgang na H44. Echt met muis en toetsenbord: kwaststreken met slepen, Ctrl en Shift,
F, Shift+spatiebalk, V en G in Sculpt Mode, Shift+A, Tab, G en E op een curve, Add Modifier met zoeken,
oogjes en klikken in de Outliner. Direct gezet (en zo genoemd): de knop Sculpt Mode, velden in de
Properties-editor (Ratio, Voxel Size, Depth, Object, Amount, Segments, Operation), het kruisje en
Apply in de kop van een modifier, Shade Smooth, en de shading-knop Wireframe.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def eerste(naam, soort):
    return next(md for md in obj(naam).modifiers if md.type == soort)


def streek(c, dx=60, dy=0, shift=False, ctrl=False, keer=1):
    van = (c[0] - dx, c[1] - dy)
    naar = (c[0] + dx, c[1] + dy)
    for _ in range(keer):
        yield from h.sleep(van, naar, knop='LEFTMOUSE', shift=shift, ctrl=ctrl, stappen=14)
        yield 0.25


def naar_sculpt():
    h.operator_in('VIEW_3D', bpy.ops.object.mode_set, mode='SCULPT')
    yield 0.6


def oogje(naam):
    namen = sorted((o.name for o in h.venster().scene.objects if o.parent is None), key=str.lower)
    plek = h.outliner_oogje(1 + namen.index(naam))
    h.muis(*plek)  # eerst erboven: een knop reageert pas als hij actief is
    yield 0.4
    h.klik(*plek)
    yield 0.4


def h45():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("modus", "h45-sculpting")
    h.check("Demo ▸ Modus", ok)
    yield 1.0
    h.check("Knop Sculpt Mode staat in de header", "sculpt" in m.interface.header)
    yield from h.klik_object("Clay")
    yield 0.4
    h.schermafdruk("h45_knop")
    yield from naar_sculpt()
    ok = yield from h.wacht_op_stap("bult")
    h.check("Knop Sculpt Mode (direct) ▸ Bult", ok)
    h.audit("H45 bult")
    yield 0.4
    h.check("Sculpt Mode: de object-pijlen zijn weg", not h.viewport()[2].show_gizmo_context)
    c = h.scherm(obj("Clay").location)
    yield from streek(c, keer=2)
    ok = yield from h.wacht_op_stap("grootte")
    h.check("Slepen over de bol ▸ Grootte", ok)
    h.schermafdruk("h45_bult")
    h.audit("H45 grootte")
    h.muis(*c)
    yield 0.2
    h.druk('F')
    yield 0.4
    for i in range(1, 6):
        h.muis(c[0] + 30 * i, c[1])
        yield 0.05
    h.klik(c[0] + 150, c[1])
    ok = yield from h.wacht_op_stap("deuk")
    h.check("F, muis, klik ▸ Deuk", ok)
    plek = (c[0], c[1] + 90)
    yield from streek(plek, ctrl=True, keer=2)
    ok = yield from h.wacht_op_stap("glad")
    h.check("Ctrl en slepen ▸ Glad", ok)
    h.schermafdruk("h45_deuk")
    yield from streek(plek, shift=True, keer=2)
    ok = yield from h.wacht_op_stap("kwast")
    h.check("Shift en slepen ▸ Kwast", ok)
    h.audit("H45 kwast")
    h.muis(*c)
    yield 0.3
    h.druk('SPACE', shift=True)
    yield 1.5
    h.schermafdruk("h45_kwasten")
    h.check("Spatiebalk: de kwastenlijst is open", h.motor().stap["id"] == "kwast")
    h.druk('ESC')
    yield 0.5
    h.druk('G')
    ok = yield from h.wacht_op_stap("eindopdracht", "h45-sculpting")
    h.check("G kiest Grab ▸ Eindopdracht", ok)
    yield 1.0
    h.check("Eindopdracht: weer in Object Mode", bpy.context.mode == 'OBJECT', bpy.context.mode)
    yield from h.klik_object("Clay")
    yield from naar_sculpt()
    c = h.scherm(obj("Clay").location)
    h.muis(*c)
    yield 0.2
    h.druk('V')
    yield 0.4
    h.check("V kiest weer Draw", bpy.context.tool_settings.sculpt.brush.name == "Draw", bpy.context.tool_settings.sculpt.brush.name)
    yield from streek(c, dx=20, keer=5)
    yield from streek((c[0] - 110, c[1] + 110), dx=20, ctrl=True, keer=3)
    yield from streek((c[0] + 110, c[1] + 110), dx=20, ctrl=True, keer=3)
    ok = yield from h.wacht_op_stap("terugblik", "h45-sculpting")
    h.check("Neus en oogkassen ▸ Terugblik", ok)
    h.schermafdruk("h45_gezicht")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h46-retopologie", 15)
    h.check("H45 klaar ▸ H46", ok)


def h46():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("tellen", "h46-retopologie")
    h.check("Demo ▸ Tellen", ok)
    yield 1.0
    h.check("H46 begint in Object Mode", bpy.context.mode == 'OBJECT', bpy.context.mode)
    h.check("Object Mode: de object-pijlen zijn terug", h.viewport()[2].show_gizmo_context)
    yield from h.klik_object("Rots")
    ok = yield from h.wacht_op_stap("kijken")
    h.check("Rots aangeklikt ▸ Kijken", ok)
    h.schermafdruk("h46_statistieken")
    _, _, space = h.viewport()
    h.check("Statistieken staan aan", space.overlay.show_stats)
    h.check("De rots heeft 20480 vlakken", len(obj("Rots").data.polygons) == 20480, len(obj("Rots").data.polygons))
    space.shading.type = 'WIREFRAME'
    ok = yield from h.wacht_op_stap("decimate")
    h.check("Wireframe (direct) ▸ Decimate", ok)
    hoe = yield from h.modifier_toevoegen('DECIMATE', "decim")
    yield 0.4
    eerste("Rots", 'DECIMATE').ratio = 0.1
    ok = yield from h.wacht_op_stap("weghalen")
    h.check(f"Add Modifier ▸ Decimate ({hoe}), Ratio 0.1 (direct) ▸ Weghalen", ok)
    h.schermafdruk("h46_decimate")
    h.operator_in('PROPERTIES', bpy.ops.object.modifier_remove, modifier=eerste("Rots", 'DECIMATE').name)
    ok = yield from h.wacht_op_stap("remesh")
    h.check("Kruisje (direct) ▸ Remesh", ok)
    hoe = yield from h.modifier_toevoegen('REMESH', "remesh")
    yield 0.4
    eerste("Rots", 'REMESH').voxel_size = 0.2
    ok = yield from h.wacht_op_stap("apply", max_s=15)
    h.check(f"Add Modifier ▸ Remesh ({hoe}), Voxel Size 0.2 (direct) ▸ Apply", ok)
    h.schermafdruk("h46_remesh")
    h.operator_in('PROPERTIES', bpy.ops.object.modifier_apply, modifier=eerste("Rots", 'REMESH').name)
    ok = yield from h.wacht_op_stap("eindopdracht", "h46-retopologie", 15)
    h.check("Apply (direct) ▸ Eindopdracht", ok)
    yield 1.0
    h.check("Eindopdracht: de rots heeft weer alle vlakken", len(obj("Rots").data.polygons) == 20480, len(obj("Rots").data.polygons))
    yield from h.klik_object("Rots")
    yield from h.modifier_toevoegen('DECIMATE', "decim")
    yield 0.4
    eerste("Rots", 'DECIMATE').ratio = 0.05
    yield 0.8
    h.check("Zonder Apply is de eindopdracht nog niet klaar", h.stap_id() == "eindopdracht", h.stap_id())
    h.operator_in('PROPERTIES', bpy.ops.object.modifier_apply, modifier=eerste("Rots", 'DECIMATE').name)
    ok = yield from h.wacht_op_stap("terugblik", "h46-retopologie", 10)
    h.check("Ratio 0.05, Apply (direct) ▸ Terugblik", ok, len(obj("Rots").data.polygons))
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h47-curves", 15)
    h.check("H46 klaar ▸ H47", ok)


def curve_punt(naam, i):
    o = obj(naam)
    return h.scherm(o.matrix_world @ o.data.splines[0].bezier_points[i].co)


def h47():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("toevoegen", "h47-curves")
    h.check("Demo ▸ Toevoegen", ok)
    yield 1.0
    naam = "BézierCurve"
    h.check("Na de demo is de scene weer leeg", obj("Demo-curve") is None and obj(naam) is None)
    yield from h.menu_zoek('A', "bezier", shift=True)
    ok = yield from h.wacht_op_stap("bewerken")
    h.check("Shift+A ▸ Bezier ▸ Bewerken", ok)
    h.audit("H47 bewerken")
    h.toets('TAB')
    ok = yield from h.wacht_op_stap("punt")
    h.check("Tab ▸ Punt", ok, bpy.context.mode)
    h.check("Edit Mode op de curve", bpy.context.mode == 'EDIT_CURVE', bpy.context.mode)
    yield 0.4
    h.schermafdruk("h47_punten")
    h.klik(*curve_punt(naam, 1))
    yield 0.5
    h.check("Klik selecteert het eindpunt", obj(naam).data.splines[0].bezier_points[1].select_control_point)
    yield from h.g_typ('G', 'Z', "1")
    ok = yield from h.wacht_op_stap("verlengen")
    h.check("G Z 1 op het eindpunt ▸ Verlengen", ok)
    yield from h.g_typ('E', 'X', "1")
    ok = yield from h.wacht_op_stap("dikte")
    h.check("E X 1 ▸ Dikte", ok, len(obj(naam).data.splines[0].bezier_points))
    h.toets('TAB')
    yield 0.6
    h.check("Weer Object Mode", bpy.context.mode == 'OBJECT', bpy.context.mode)
    area, _ = h.editor('PROPERTIES')
    area.spaces.active.context = 'DATA'
    yield 0.6
    h.schermafdruk("h47_groene_tab")
    obj(naam).data.bevel_depth = 0.1
    ok = yield from h.wacht_op_stap("eindopdracht", "h47-curves")
    h.check("Bevel Depth 0.1 (direct) ▸ Eindopdracht", ok)
    yield 1.0
    h.check("Eindopdracht: de oude curve is weg", obj(naam) is None)
    yield from h.menu_zoek('A', "bezier", shift=True)
    yield 0.4
    h.toets('TAB')
    yield 0.6
    h.klik(*curve_punt(naam, 1))
    yield 0.5
    for as_, getal in (('X', "1"), ('Z', "1"), ('Y', "1")):
        yield from h.g_typ('E', as_, getal)
        yield 0.3
    h.check("Vijf punten", len(obj(naam).data.splines[0].bezier_points) == 5, len(obj(naam).data.splines[0].bezier_points))
    h.toets('TAB')
    yield 0.6
    obj(naam).data.bevel_depth = 0.08
    ok = yield from h.wacht_op_stap("terugblik", "h47-curves")
    h.check("Vijf punten en dikte (direct) ▸ Terugblik", ok)
    h.schermafdruk("h47_buis")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h48-boolean", 15)
    h.check("H47 klaar ▸ H48", ok)


def h48():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("toevoegen", "h48-boolean")
    h.check("Demo ▸ Toevoegen", ok)
    yield 1.0
    yield from h.outliner_klik("Block")
    hoe = yield from h.modifier_toevoegen('BOOLEAN', "boolean")
    ok = yield from h.wacht_op_stap("mes")
    h.check(f"Block in de Outliner, Add Modifier ▸ Boolean ({hoe}) ▸ Mes", ok)
    eerste("Block", 'BOOLEAN').object = obj("Cutter")
    ok = yield from h.wacht_op_stap("verbergen")
    h.check("Object: Cutter (direct) ▸ Verbergen", ok)
    yield from oogje("Cutter")
    ok = yield from h.wacht_op_stap("operatie")
    h.check("Oogje van Cutter ▸ Operatie", ok)
    yield 0.4
    h.schermafdruk("h48_gat")
    eerste("Block", 'BOOLEAN').operation = 'INTERSECT'
    ok = yield from h.wacht_op_stap("verschuiven")
    h.check("Intersect (direct) ▸ Verschuiven", ok)
    yield 0.4
    h.schermafdruk("h48_intersect")
    eerste("Block", 'BOOLEAN').operation = 'DIFFERENCE'
    yield from oogje("Cutter")
    yield from h.outliner_klik("Cutter")
    h.check("Cutter is weer zichtbaar en gekozen", not obj("Cutter").hide_get() and obj("Cutter").select_get())
    yield from h.g_typ('G', 'Y', "0.5")
    ok = yield from h.wacht_op_stap("eindopdracht", "h48-boolean")
    h.check("Difference (direct), G Y 0.5 ▸ Eindopdracht", ok)
    yield 1.0
    h.check("Eindopdracht: er is ook een Drill", obj("Drill") is not None)
    yield from h.outliner_klik("Block")
    for i, mes in enumerate(("Cutter", "Drill")):
        h.operator_in('PROPERTIES', bpy.ops.object.modifier_add, type='BOOLEAN')
        yield 0.3
        [md for md in obj("Block").modifiers if md.type == 'BOOLEAN'][i].object = obj(mes)
        yield 0.2
    yield from oogje("Cutter")
    yield from oogje("Drill")
    ok = yield from h.wacht_op_stap("terugblik", "h48-boolean")
    h.check("Twee Booleans (direct), twee oogjes ▸ Terugblik", ok)
    h.schermafdruk("h48_twee_gaten")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h49-hard-surface", 15)
    h.check("H48 klaar ▸ H49", ok)


def h49():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("boolean", "h49-hard-surface")
    h.check("Demo ▸ Boolean", ok)
    yield 1.0
    yield from h.outliner_klik("Block")
    yield from h.modifier_toevoegen('BOOLEAN', "boolean")
    eerste("Block", 'BOOLEAN').object = obj("Cutter")
    yield from oogje("Cutter")
    ok = yield from h.wacht_op_stap("bevel")
    h.check("Boolean met Cutter, oogje ▸ Bevel", ok)
    hoe = yield from h.modifier_toevoegen('BEVEL', "bevel")
    ok = yield from h.wacht_op_stap("instellen")
    h.check(f"Add Modifier ▸ Bevel ({hoe}) ▸ Instellen", ok)
    bevel = eerste("Block", 'BEVEL')
    bevel.width, bevel.segments = 0.05, 3
    ok = yield from h.wacht_op_stap("glad")
    h.check("Amount en Segments (direct) ▸ Glad", ok)
    h.operator_in('VIEW_3D', bpy.ops.object.shade_smooth)
    ok = yield from h.wacht_op_stap("weighted")
    h.check("Shade Smooth (direct) ▸ Weighted", ok)
    yield 0.4
    h.schermafdruk("h49_vlekkerig")
    hoe = yield from h.modifier_toevoegen('WEIGHTED_NORMAL', "weighted")
    h.schermafdruk("h49_strak")
    ok = yield from h.wacht_op_stap("eindopdracht", "h49-hard-surface")
    h.check(f"Add Modifier ▸ Weighted Normal ({hoe}) ▸ Eindopdracht", ok)
    yield 1.0
    yield from h.outliner_klik("Block")
    for soort in ('BOOLEAN', 'BEVEL', 'WEIGHTED_NORMAL'):
        h.operator_in('PROPERTIES', bpy.ops.object.modifier_add, type=soort)
        yield 0.3
    eerste("Block", 'BOOLEAN').object = obj("Cutter")
    h.operator_in('VIEW_3D', bpy.ops.object.shade_smooth)
    ok = yield from h.wacht_op_stap("terugblik", "h49-hard-surface")
    h.check("Boolean, Bevel, Weighted Normal, Shade Smooth (direct) ▸ Terugblik", ok)
    h.audit("H49 terugblik")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 49, 20)
    h.check("H49 klaar", ok, m.modus)


HOOFDSTUKKEN = {"h45-sculpting": h45, "h46-retopologie": h46, "h47-curves": h47, "h48-boolean": h48, "h49-hard-surface": h49}


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    h.check("Venster zichtbaar", h.venster_zichtbaar())
    begonnen = False
    for les_id, hoofdstuk in HOOFDSTUKKEN.items():
        begonnen = begonnen or m.les["id"] == les_id
        if begonnen:
            yield from hoofdstuk()


h.draai(test)
