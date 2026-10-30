# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H03–H05: standpunten, draaien en schalen, van begin tot eind.

Begint met de voortgang na H02 (voortgang_na_h02.json). De navigatie-gizmo, R en S worden
met gesimuleerde muis en toetsen bediend; getallen worden getypt zoals een student dat doet.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402


def obj(naam):
    return bpy.data.objects.get(naam)


def klik_object(naam):
    h.klik(*h.scherm(obj(naam).location))
    yield 0.3


def klik_bol(as_, positief=True):
    """Klik op een bol van de Navigation gizmo; probeert een paar stralen als de eerste mist."""
    rv3d = h.viewport()[2].region_3d
    voor = rv3d.view_rotation.copy()
    for straal in (0.8, 0.7, 0.9, 0.6):
        h.klik(*h.navigatie_bol(as_, positief, straal))
        yield 0.6
        if voor.rotation_difference(rv3d.view_rotation).angle > 0.05:
            return straal
    return None


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Start in H03 met de demo", ok and m.les["id"] == "h03-standpunten" and m.modus == "demo", m.modus)
    yield 3.0
    h.schermafdruk("h03_00_demo")
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("schuin", "h03-standpunten")
    h.check("Demo H03 ▸ Schuin", ok)
    w = h.venster()
    _, region, space = h.viewport()
    h.check("Navigation gizmo nog verborgen", not space.show_gizmo_navigate)
    h.op("verder")
    ok = yield from h.wacht_op_stap("zijkant")
    h.check("Schuin ▸ Zijkant", ok)
    h.audit("H03 zijkant")
    h.check("Navigation gizmo zichtbaar, geen knoppen ernaast",
            space.show_gizmo_navigate and not bpy.context.preferences.view.show_navigate_ui)
    yield 0.5
    h.schermafdruk("h03_gizmo")
    straal = yield from klik_bol("X")
    ok = yield from h.wacht_op_stap("voorkant")
    h.check("Klik op de X-bol ▸ Voorkant", ok, f"straal {straal}")
    straal = yield from klik_bol("Y")
    ok = yield from h.wacht_op_stap("bovenkant")
    h.check("Klik op de Y-bol ▸ Bovenkant", ok, f"straal {straal}")
    straal = yield from klik_bol("Z")
    ok = yield from h.wacht_op_stap("orthografisch")
    h.check("Klik op de Z-bol ▸ Orthografisch", ok, f"straal {straal}")
    h.check("Aanzicht via de gizmo is orthografisch", space.region_3d.view_perspective == 'ORTHO')
    cx, cy = h.midden()
    yield from h.sleep((cx, cy), (cx + 120, cy + 60))
    ok = yield from h.wacht_op_stap("eindopdracht", "h03-standpunten")
    h.check("Even draaien ▸ weer perspectief ▸ Eindopdracht", ok and space.region_3d.view_perspective == 'PERSP')
    h.check("Eindopdracht: verse kubus op de oorsprong", obj("Cube").location.length < 1e-4 and not obj("Cube").select_get())
    yield from klik_object("Cube")
    for as_, getal in (("X", "2"), ("Y", "-3"), ("Z", "1.5")):
        yield from h.g_typ('G', as_, getal)
    ok = yield from h.wacht_op_stap("terugblik", "h03-standpunten")
    h.check("Kubus in het zwevende spookvak ▸ Terugblik", ok, tuple(round(v, 2) for v in obj("Cube").location))
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h04-draaien", 15)
    h.check("H03 klaar ▸ H04", ok)

    # --- H04 Draaien -----------------------------------------------------------------------
    yield 4.0
    h.schermafdruk("h04_00_demo")
    ok = yield from h.wacht_op_stap("selecteren", "h04-draaien", 20)
    h.check("Demo H04 loopt af ▸ Selecteren", ok)
    h.check("Pijl staat in de scene", obj("Arrow") is not None and [o.name for o in w.scene.objects] == ["Arrow"])
    h.audit("H04 selecteren")
    h.muis(cx, cy)
    h.druk('R')
    yield 0.3
    h.check("R werkt nog niet vóór de stap R", not w.modal_operators)
    yield from klik_object("Arrow")
    ok = yield from h.wacht_op_stap("r-vrij")
    h.check("Selecteren ▸ R vrij", ok)
    h.audit("H04 R vrij")
    c = Vector(h.scherm(obj("Arrow").location))
    h.muis(*(c + Vector((160, 0))))
    yield 0.1
    h.druk('R')
    yield 0.1
    for i in range(1, 11):
        hoek = math.radians(9 * i)
        h.muis(*(c + Vector((160 * math.cos(hoek), 160 * math.sin(hoek)))))
        yield 0.03
    h.klik(*(c + Vector((0, 160))))
    ok = yield from h.wacht_op_stap("r-as")
    h.check("R + muis in een boog ▸ R met as", ok)
    yield from h.g_typ('R', 'Z', "45")
    ok = yield from h.wacht_op_stap("r-getal")
    h.check("R, Z, 45 ▸ R met getal", ok)
    yield from h.g_typ('R', 'Z', "90")
    ok = yield from h.wacht_op_stap("eindopdracht", "h04-draaien")
    h.check("R, Z, 90 ▸ Eindopdracht", ok)
    yield 1.0
    h.schermafdruk("h04_eindopdracht")
    yield from klik_object("Arrow")
    pijl = obj("Arrow")
    yield from h.g_typ('R', 'Z', "90")
    if (pijl.matrix_world.to_3x3() @ Vector((0, 1, 0))).x > 0:  # de draairichting hangt af van het aanzicht
        yield from h.g_typ('R', 'Z', "180")
    yield from h.g_typ('R', 'Y', "45")
    if (pijl.matrix_world.to_3x3() @ Vector((0, 1, 0))).z < 0:
        yield from h.g_typ('R', 'Y', "-90")
    ok = yield from h.wacht_op_stap("terugblik", "h04-draaien")
    richting = pijl.matrix_world.to_3x3() @ Vector((0, 1, 0))
    h.check("Pijl wijst naar de stip ▸ Terugblik", ok, tuple(round(v, 2) for v in richting))
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h05-schalen", 15)
    h.check("H04 klaar ▸ H05", ok)

    # --- H05 Schalen -----------------------------------------------------------------------
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("selecteren", "h05-schalen", 20)
    h.check("Esc ▸ H05 Selecteren", ok)
    yield from klik_object("Cube")
    ok = yield from h.wacht_op_stap("s-vrij")
    h.check("Selecteren ▸ S vrij", ok)
    h.audit("H05 S vrij")
    c = Vector(h.scherm(obj("Cube").location))
    h.muis(*(c + Vector((100, 0))))
    yield 0.1
    h.druk('S')
    yield 0.1
    for i in range(1, 11):
        h.muis(*(c + Vector((100 + 15 * i, 0))))
        yield 0.03
    h.klik(*(c + Vector((250, 0))))
    ok = yield from h.wacht_op_stap("s-as")
    h.check("S + muis ▸ S met as", ok, tuple(round(v, 2) for v in obj("Cube").scale))
    yield from h.g_typ('S', 'Z', "1.5")
    ok = yield from h.wacht_op_stap("s-getal")
    h.check("S, Z, 1.5 ▸ S met getal", ok)
    yield from h.g_typ('S', None, "2")
    ok = yield from h.wacht_op_stap("eindopdracht", "h05-schalen")
    h.check("S, 2 ▸ Eindopdracht", ok)
    h.check("Verse kubus met schaal 1", tuple(obj("Cube").scale) == (1.0, 1.0, 1.0))
    yield 1.0
    h.schermafdruk("h05_eindopdracht")
    yield from klik_object("Cube")
    for as_, getal in (("X", "2"), ("Y", "0.5"), ("Z", "0.1")):
        yield from h.g_typ('S', as_, getal)
    ok = yield from h.wacht_op_stap("terugblik", "h05-schalen")
    h.check("Plank op maat ▸ Terugblik", ok, tuple(round(v, 2) for v in obj("Cube").scale))
    h.audit("H05 terugblik")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or (m.les and m.les["nummer"] > 5), 15)
    h.check("H05 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*.png"))
    h.check("Voortgangskaarten H03, H04 en H05", len(kaarten) == 3, kaarten)


h.draai(test)
