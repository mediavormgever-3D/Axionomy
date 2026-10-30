# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H14–H18: Edit Mode, selecteren, vervormen, extruderen en loop cuts.

Begint met de voortgang na H13. Vertices, edges en faces worden aangeklikt op hun plek op het
scherm; G, R, S, E en Ctrl+R met gesimuleerde toetsen. Lukt de loop cut niet met de muis (de edge
moet onder de muis "oplichten"), dan gebruikt de test dezelfde operator en meldt dat.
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
    yield from h.klik_object(naam)
    h.muis(*h.midden())
    h.druk('TAB')
    yield 0.5


def aantallen(naam="Cube"):
    o = obj(naam)
    bm = bmesh.from_edit_mesh(o.data) if o.mode == 'EDIT' else None
    if bm is not None:
        return len(bm.verts), len(bm.edges), len(bm.faces)
    return len(o.data.vertices), len(o.data.edges), len(o.data.polygons)


def loop_cut(rand_midden, cuts=1):
    """Ctrl+R met de muis op een rand; eventueel scrollen voor meer snedes; klik en rechtsklik.
    Geeft 'muis' of 'operator' terug."""
    voor = aantallen()[0]
    plek = Vector(h.scherm(Vector(rand_midden)))
    h.muis(*(plek + Vector((6, 0))))
    yield 0.2
    h.druk('R', ctrl=True)
    yield 0.2
    h.muis(*plek)
    yield 0.4
    for _ in range(cuts - 1):
        h._event('WHEELUPMOUSE', 'PRESS', *plek)
        yield 0.15
    h.klik(*plek)
    yield 0.3
    h.druk('RIGHTMOUSE')
    yield 0.5
    if aantallen()[0] > voor:
        return "muis"
    # Terugval: dezelfde operator, op de edge die het dichtst bij het randmidden ligt.
    for _ in h.venster().modal_operators:
        h.druk('ESC')
        yield 0.2
    o = obj("Cube")
    bm = bmesh.from_edit_mesh(o.data)
    lokaal = o.matrix_world.inverted() @ Vector(rand_midden)
    edge = min(bm.edges, key=lambda e: ((e.verts[0].co + e.verts[1].co) / 2 - lokaal).length)
    h.operator_in('VIEW_3D', bpy.ops.mesh.loopcut_slide,
                  MESH_OT_loopcut={"number_cuts": cuts, "object_index": 0, "edge_index": edge.index},
                  TRANSFORM_OT_edge_slide={"value": 0.0})
    yield 0.5
    return "operator"


def h14():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("editmode", "h14-mesh")
    h.check("Demo ▸ Edit Mode", ok)
    h.audit("H14 editmode")
    yield from naar_edit()
    ok = yield from h.wacht_op_stap("vertices")
    h.check("Tab ▸ Edit Mode ▸ Vertices", ok and obj("Cube").mode == 'EDIT')
    _, _, space = h.viewport()
    h.check("Header met Object Mode / Edit Mode", "modus" in m.interface.header and space.show_region_header)
    yield 0.5
    h.schermafdruk("h14_editmode")
    yield from klik_punt((1, -1, 1))
    ok = yield from h.wacht_op_stap("edges")
    h.check("Eén vertex aangeklikt ▸ Edges", ok)
    yield from klik_punt((-1, -1, 1), shift=True)
    ok = yield from h.wacht_op_stap("faces")
    h.check("Shift-klik op de buur-vertex ▸ Faces", ok)
    yield from klik_punt((-1, -1, -1), shift=True)
    yield from klik_punt((1, -1, -1), shift=True)
    ok = yield from h.wacht_op_stap("terug")
    h.check("Vier vertices van één zijde ▸ Terug", ok)
    h.muis(*h.midden())
    h.druk('TAB')
    ok = yield from h.wacht_op_stap("eindopdracht", "h14-mesh")
    h.check("Tab ▸ Object Mode ▸ Eindopdracht", ok and obj("Cube").mode == 'OBJECT')
    yield from naar_edit()
    yield from klik_punt((1, 1, 1))
    for punt in ((-1, 1, 1), (-1, -1, 1), (1, -1, 1)):
        yield from klik_punt(punt, shift=True)
    ok = yield from h.wacht_op_stap("terugblik", "h14-mesh")
    h.check("Vier vertices van de bovenkant ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h15-selecteren-edit", 15)
    h.check("H14 klaar ▸ H15 (weer in Object Mode)", ok and obj("Cube").mode == 'OBJECT')


def h15():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("naar-edit", "h15-selecteren-edit")
    h.check("Demo ▸ Naar Edit Mode", ok)
    yield from naar_edit()
    ok = yield from h.wacht_op_stap("face-select")
    h.check("Tab ▸ Face select", ok)
    h.audit("H15 face select")
    h.muis(*h.midden())
    h.druk('THREE')
    yield 0.3
    yield from klik_punt((0, 0, 1))
    ok = yield from h.wacht_op_stap("edge-select")
    h.check("3 en klik op het bovenvlak ▸ Edge select", ok)
    h.muis(*h.midden())
    h.druk('TWO')
    yield 0.3
    yield from klik_punt((0, -1, 1))
    ok = yield from h.wacht_op_stap("xray")
    h.check("2 en klik op een rand ▸ X-Ray", ok)
    h.muis(*h.midden())
    h.druk('Z', alt=True)
    ok = yield from h.wacht_op_stap("eindopdracht", "h15-selecteren-edit")
    _, _, space = h.viewport()
    h.check("Alt+Z ▸ X-Ray aan ▸ Eindopdracht", ok and space.shading.show_xray)
    yield 0.5
    h.schermafdruk("h15_xray")
    h.muis(*h.midden())
    h.druk('THREE')
    yield 0.3
    yield from klik_punt((0, 0, -1))
    ok = yield from h.wacht_op_stap("terugblik", "h15-selecteren-edit")
    h.check("Onderkant geselecteerd (door X-Ray heen) ▸ Terugblik", ok)
    h.druk('Z', alt=True)  # X-Ray weer uit
    yield 0.2
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h16-vervormen", 15)
    h.check("H15 klaar ▸ H16", ok)


def bovenvlak(z_boven=2.0):
    yield from naar_edit()
    h.muis(*h.midden())
    h.druk('THREE')
    yield 0.3
    yield from klik_punt((0, 0, z_boven))


def h16():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("g-vlak", "h16-vervormen")
    h.check("Demo ▸ G op een vlak", ok)
    h.audit("H16 g-vlak")
    yield from bovenvlak()
    yield from h.g_typ('G', 'Z', "1")
    ok = yield from h.wacht_op_stap("s-vlak")
    h.check("Bovenvlak G Z 1 ▸ S", ok)
    yield from h.g_typ('S', None, "0.5")
    ok = yield from h.wacht_op_stap("r-vlak")
    h.check("S 0.5 ▸ R", ok)
    yield from h.g_typ('R', 'Z', "45")
    ok = yield from h.wacht_op_stap("eindopdracht", "h16-vervormen")
    h.check("R Z 45 ▸ Eindopdracht (verse kubus, Object Mode)", ok and obj("Cube").mode == 'OBJECT')
    yield 0.5
    h.schermafdruk("h16_vervormd_voor_reset")
    yield from bovenvlak()
    yield from h.g_typ('G', 'Z', "1.5")
    yield from h.g_typ('S', None, "0")
    ok = yield from h.wacht_op_stap("terugblik", "h16-vervormen")
    h.check("Piramide met een punt op 3,5 m ▸ Terugblik", ok)
    yield 0.4
    h.schermafdruk("h16_piramide")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h17-extruderen", 15)
    h.check("H16 klaar ▸ H17", ok)


def h17():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("extrude", "h17-extruderen")
    h.check("Demo ▸ Extrude", ok)
    h.audit("H17 extrude")
    yield from bovenvlak()
    yield from h.g_typ('E', None, "1")
    ok = yield from h.wacht_op_stap("extrude-getal")
    h.check("E op het bovenvlak ▸ Extrude met getal", ok, aantallen())
    yield from h.g_typ('E', None, "1")
    ok = yield from h.wacht_op_stap("eindopdracht", "h17-extruderen")
    h.check("E 1 ▸ Eindopdracht", ok)
    yield from bovenvlak()
    yield from h.g_typ('E', None, "3")
    yield from klik_punt((1, 0, 1))
    yield from h.g_typ('E', None, "2")
    ok = yield from h.wacht_op_stap("terugblik", "h17-extruderen")
    h.check("Toren met uitbouw ▸ Terugblik", ok, aantallen())
    yield 0.4
    h.schermafdruk("h17_toren")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h18-loop-cuts", 15)
    h.check("H17 klaar ▸ H18", ok)


def h18():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("loopcut", "h18-loop-cuts")
    h.check("Demo ▸ Loop cut", ok)
    h.audit("H18 loopcut")
    yield from naar_edit()
    hoe = yield from loop_cut((-1, -1, 1))
    ok = yield from h.wacht_op_stap("meerdere")
    h.check(f"Ctrl+R op een rand ({hoe}) ▸ Meerdere", ok, aantallen())
    hoe = yield from loop_cut((0, -1, 2), cuts=2)
    ok = yield from h.wacht_op_stap("eindopdracht", "h18-loop-cuts")
    h.check(f"Ctrl+R met scrollwiel, twee snedes ({hoe}) ▸ Eindopdracht", ok, aantallen())
    yield from naar_edit()
    hoe1 = yield from loop_cut((-1, -1, 1), cuts=2)
    hoe2 = yield from loop_cut((0, -1, 2), cuts=2)
    ok = yield from h.wacht_op_stap("terugblik", "h18-loop-cuts")
    h.check(f"Raster van 3 bij 3 ({hoe1}, {hoe2}) ▸ Terugblik", ok, aantallen())
    yield 0.4
    h.schermafdruk("h18_raster")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 18, 15)
    h.check("H18 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*.png"))
    h.check("Voortgangskaart H18 gemaakt", any("H18" in k for k in kaarten), kaarten)


HOOFDSTUKKEN = {"h14-mesh": h14, "h15-selecteren-edit": h15, "h16-vervormen": h16,
                "h17-extruderen": h17, "h18-loop-cuts": h18}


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
