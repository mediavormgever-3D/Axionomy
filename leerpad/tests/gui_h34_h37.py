# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H34–H37: UV-mapping.

Begint met de voortgang na H33. Echt met muis en toetsenbord: Tab, A, 1/2/3, klikken op vlakken en
randen, Alt-klik op een ring, het U-menu, zoomen in de UV Editor, G en S in de UV Editor, Shift+A in
de Shader Editor en verbinden door te slepen. Direct gezet (en zo genoemd): de afbeelding in een
Image Texture (New of Open), en de seams van de doos in de eindopdracht van H36.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def uv_regio():
    return h.editor('IMAGE_EDITOR')[1]


def in_uv(fx=0.5, fy=0.5):
    r = uv_regio()
    return r.x + r.width * fx, r.y + r.height * fy


def vp_toets(*toetsen):
    """Toetsen indrukken met de muis midden in de viewport."""
    h.muis(*h.midden())
    for t in toetsen:
        h.druk(t)
        yield 0.3


def u_menu(letter):
    """Het U-menu openen en een item kiezen met zijn sneltoets in het menu (S, M, C, U)."""
    h.muis(*h.midden())
    h.druk('U')
    yield 0.5
    h.druk(letter)
    yield 0.6


def uv_transform(toets, getal):
    x, y = in_uv()
    h.muis(x, y)
    h.druk('A')
    yield 0.2
    h.druk(toets)
    yield 0.2
    yield from h.typ(getal)
    h.druk('RET')
    yield 0.4


def op_ring(midden, z, hoek):
    """Een punt op een rand van een cilinder met straal 1, tussen twee hoekpunten in."""
    a = math.radians(hoek)
    return h.scherm(Vector((midden[0] + math.cos(a), midden[1] + math.sin(a), z)))


def home():
    h.shader_toets('HOME')
    yield 0.8


def bsdf(naam):
    return obj(naam).active_material.node_tree.nodes["Principled BSDF"]


def beeld_node(naam):
    return next(n for n in obj(naam).active_material.node_tree.nodes if n.bl_idname == "ShaderNodeTexImage")


def verbind(van, rij_van, naar, rij_naar):
    yield from h.sleep(h.node_plek(van, rij_van, rechts=True), h.node_plek(naar, rij_naar), knop='LEFTMOUSE', stappen=16)
    yield 0.5


def h34():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("uv-editor", "h34-waarom-uv")
    h.check("Demo ▸ UV Editor", ok)
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("UV Editor erbij; Shader Editor en Timeline weg (uit)", "UV" in typen and "ShaderNodeTree" not in typen and "TIMELINE" not in typen, typen)
    space = h.editor('IMAGE_EDITOR')[0].spaces.active
    h.check("UV Editor zonder header, Toolbar en Sidebar", not space.show_region_header and not space.show_region_toolbar and not space.show_region_ui)
    h.check("Demo opgeruimd: geen demo-objecten", not [o for o in bpy.data.objects if o.name.startswith("Demo")])
    h.audit("H34 uv-editor")
    yield 1.0
    yield from h.klik_object("Cube")
    yield from vp_toets('TAB')
    ok = yield from h.wacht_op_stap("alles")
    h.check("Kubus aangeklikt, Tab ▸ Alles", ok)
    yield from vp_toets('A')
    ok = yield from h.wacht_op_stap("een-vlak")
    h.check("A ▸ Eén vlak", ok)
    yield 0.6
    h.schermafdruk("h34_uitgevouwen")
    yield from vp_toets('THREE')
    h.klik(*h.scherm(Vector((0, 0, 2))))
    ok = yield from h.wacht_op_stap("rondkijken")
    h.check("3, klik op de bovenkant ▸ Rondkijken", ok)
    x, y = in_uv()
    h.muis(x, y)
    for _ in range(4):
        h._event('WHEELUPMOUSE', 'PRESS', x, y)
        yield 0.1
    ok = yield from h.wacht_op_stap("eindopdracht", "h34-waarom-uv")
    h.check("Zoomen in de UV Editor ▸ Eindopdracht", ok)
    h.toets('LEFTMOUSE', shift=True, plek=h.scherm(Vector((1, 0, 1))))
    ok = yield from h.wacht_op_stap("terugblik", "h34-waarom-uv")
    h.check("Shift-klik op een tweede vlak ▸ Terugblik", ok)
    yield 0.6
    h.schermafdruk("h34_twee_vlakken")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h35-unwrap", 15)
    h.check("H34 klaar ▸ H35", ok)


def h35():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("kijk", "h35-unwrap")
    h.check("Demo ▸ Kijk", ok)
    yield 1.0
    yield from h.klik_object("Plank")
    yield from vp_toets('TAB', 'A')
    yield 0.8
    r, sp = uv_regio(), h.editor('IMAGE_EDITOR')[0].spaces.active
    breedte = sp.zoom[0] * sp.image.size[0] if sp.image else 0
    h.check("UV Editor past zich aan: de hele afbeelding in beeld, ook na inzoomen in H34",
            0 < breedte <= r.width + 2 and sp.image is not None, (breedte, r.width))
    ok = yield from h.wacht_op_stap("smart")
    h.check("Plank, Tab, A ▸ Smart UV Project", ok)
    h.audit("H35 smart")
    yield from u_menu('S')
    ok = yield from h.wacht_op_stap("verplaatsen")
    h.check("U ▸ Smart UV Project (echt menu) ▸ Verplaatsen", ok)
    h.check("Niets meer uitgerekt", m.omg is not None and __import__("leerpad.engine.predicaten", fromlist=["x"]).uv_niet_uitgerekt({"object": "Plank"}, m.omg))
    yield 0.6
    h.schermafdruk("h35_smart")
    x, y = in_uv()
    h.muis(x, y)
    h.druk('A')
    yield 0.2
    h.druk('G')
    yield 0.2
    for i in range(1, 7):  # in stapjes en ver genoeg, zoals een mens
        h.muis(x + 40 * i, y + 20 * i)
        yield 0.05
    h._event('LEFTMOUSE', 'PRESS', x + 240, y + 120)
    h._event('LEFTMOUSE', 'RELEASE', x + 240, y + 120)
    ok = yield from h.wacht_op_stap("kleiner")
    h.check("G in de UV Editor, klik ▸ Kleiner", ok)
    yield from uv_transform('S', "0.5")
    ok = yield from h.wacht_op_stap("eindopdracht", "h35-unwrap")
    h.check("S 0.5 in de UV Editor ▸ Eindopdracht", ok)
    yield from uv_transform('S', "3")
    ok = yield from h.wacht_op_stap("terugblik", "h35-unwrap")
    h.check("S 3 in de UV Editor: fijner patroon ▸ Terugblik", ok)
    yield 0.6
    h.schermafdruk("h35_fijn")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h36-seams", 15)
    h.check("H35 klaar ▸ H36", ok)


def h36():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("randen", "h36-seams")
    h.check("Demo ▸ Randen", ok)
    yield 1.0
    blik = (0, -2.5)
    yield from h.klik_object("Blik")
    yield from vp_toets('TAB', 'TWO')
    ok = yield from h.wacht_op_stap("lus")
    h.check("Blik, Tab, 2 ▸ Lus", ok)
    h.audit("H36 lus")
    h.toets('LEFTMOUSE', alt=True, plek=op_ring(blik, 2, -50.6))
    ok = yield from h.wacht_op_stap("naad")
    h.check("Alt-klik op de bovenste ring ▸ Naad", ok)
    yield from u_menu('M')
    ok = yield from h.wacht_op_stap("onderkant")
    h.check("U ▸ Mark Seam ▸ Onderkant", ok)
    h.toets('LEFTMOUSE', alt=True, plek=op_ring(blik, 0, -50.6))
    yield 0.4
    yield from u_menu('M')
    ok = yield from h.wacht_op_stap("zijrand")
    h.check("Onderste ring, U ▸ Mark Seam ▸ Zijrand", ok)
    a = math.radians(-45)
    h.klik(*h.scherm(Vector((blik[0] + math.cos(a), blik[1] + math.sin(a), 1))))
    yield 0.4
    yield from u_menu('M')
    ok = yield from h.wacht_op_stap("unwrap")
    h.check("Staande rand, U ▸ Mark Seam ▸ Unwrap", ok)
    yield from vp_toets('A')
    yield from u_menu('U')
    ok = yield from h.wacht_op_stap("eindopdracht", "h36-seams")
    h.check("A, U ▸ Unwrap: drie stukken ▸ Eindopdracht", ok)
    yield 0.6
    h.schermafdruk("h36_blik")
    yield from vp_toets('TAB')
    yield from h.klik_object("Doos")
    yield from vp_toets('TAB')
    # Direct gezet: zeven randen van de doos als seam, zodat hij als een kruis openvouwt.
    bm = bmesh.from_edit_mesh(obj("Doos").data)
    for e in bm.edges:
        a_, b_ = e.verts[0].co, e.verts[1].co
        staand = abs(a_.z - b_.z) > 0.5
        boven = a_.z > 0 and b_.z > 0 and not (a_.y > 0 and b_.y > 0)
        e.seam = staand or boven
    bmesh.update_edit_mesh(obj("Doos").data)
    yield from vp_toets('A')
    yield from u_menu('U')
    ok = yield from h.wacht_op_stap("terugblik", "h36-seams", 15)
    h.check("Doos: 7 seams (direct), A, U ▸ Unwrap ▸ Terugblik", ok)
    yield 0.6
    h.schermafdruk("h36_doos")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h37-textuur-controleren", 15)
    h.check("H36 klaar ▸ H37", ok)


def hout():
    from leerpad import platform
    return bpy.data.images.load(str(platform.texturemap() / "hout.png"), check_existing=True)


def h37():
    from leerpad import platform
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("raster", "h37-textuur-controleren")
    h.check("Demo ▸ Raster", ok)
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("Shader Editor en UV Editor samen; Timeline weg", "UV" in typen and "ShaderNodeTree" in typen and "TIMELINE" not in typen, typen)
    h.check("hout.png staat in de map Textures, ook zonder H32", (platform.texturemap() / "hout.png").exists())
    yield 1.0
    yield from h.klik_object("Plank")
    yield from home()
    yield from h.shader_toevoegen("image texture")
    node = beeld_node("Plank")
    node.location = (bsdf("Plank").location.x - 320, bsdf("Plank").location.y)
    grid = bpy.data.images.new("Color Grid", 1024, 1024)
    grid.generated_type = 'COLOR_GRID'
    node.image = grid
    ok = yield from h.wacht_op_stap("verbinden")
    h.check("Shift+A ▸ Image Texture, Color Grid (direct, als New) ▸ Verbinden", ok)
    yield from home()
    yield from verbind(node, 33, bsdf("Plank"), 55)
    ok = yield from h.wacht_op_stap("uitvouwen")
    h.check("Van Color naar Base Color gesleept ▸ Uitvouwen", ok)
    yield from vp_toets('TAB', 'A')
    yield from u_menu('S')
    ok = yield from h.wacht_op_stap("echt")
    h.check("Tab, A, U ▸ Smart UV Project: hokjes vierkant ▸ Echt", ok)
    yield 0.8
    h.schermafdruk("h37_raster")
    yield from vp_toets('TAB')
    node.image = hout()
    ok = yield from h.wacht_op_stap("eindopdracht", "h37-textuur-controleren")
    h.check("hout.png (direct, als Open) ▸ Eindopdracht", ok)
    yield from h.klik_object("Kist")
    yield from home()
    yield from h.shader_toevoegen("image texture")
    kist = beeld_node("Kist")
    kist.location = (bsdf("Kist").location.x - 320, bsdf("Kist").location.y)
    kist.image = hout()
    yield from home()
    yield from verbind(kist, 33, bsdf("Kist"), 55)
    yield from vp_toets('TAB', 'A')
    yield from u_menu('S')
    yield from vp_toets('TAB')
    ok = yield from h.wacht_op_stap("terugblik", "h37-textuur-controleren", 15)
    h.check("Kist: hout.png, Smart UV Project ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h37_kist")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 37, 20)
    h.check("H37 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*H37*.png"))
    h.check("Voortgangskaart H37 gemaakt", bool(kaarten), kaarten)


HOOFDSTUKKEN = {"h34-waarom-uv": h34, "h35-unwrap": h35, "h36-seams": h36, "h37-textuur-controleren": h37}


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
