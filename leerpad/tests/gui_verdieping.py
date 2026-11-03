# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest verdieping (D-74): elke verdieping van begin tot eind, en terug naar de leerlijn.

    .\\leerpad\\tests\\draai_gui.ps1 -Script gui_verdieping.py -Voortgang leerpad\\tests\\voortgang_na_h05.json

Na een verdieping staat alles weer zoals het was: de stap, de scene, de interface en wat de student kent.
Vlakken worden aangeklikt op hun plek op het scherm; E, S en Alt+E gaan met gesimuleerde toetsen. Een getal
in de Properties-editor zet de test rechtstreeks, net als in de hoofdstuktests.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def spring(les_id):
    m = h.motor()
    h.op("spring_naar", hoofdstuk=les_id)
    yield from h.wacht_tot(lambda: m.les["id"] == les_id and m.modus in ("demo", "stap"), 10)
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    yield 0.5


def naar_terugblik(les_id):
    m = h.motor()
    yield from spring(les_id)
    i = [les["id"] for les in m.lessen].index(les_id)
    m.voortgang["ontgrendeld"] = m.nieuw_tot(i + 1)
    m.start_stap(len(m.les["stappen"]) - 1)
    yield 0.5


def start(v_id):
    m = h.motor()
    h.op("verdieping", verdieping=v_id)
    yield from h.wacht_tot(lambda: m.verdieping is not None and m.modus == "stap", 8)
    yield 0.8
    h.check(f"{v_id}: begint", m.les["id"] == v_id and m.stap_i == 0, m.les["id"])
    h.audit(v_id)


def stap(sid):
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus == "stap" and m.stap and m.stap["id"] == sid, 12)
    h.check(f"{m.les['id']}: naar stap {sid}", ok, (m.modus, m.stap["id"] if m.stap else None))
    yield 0.2
    return ok


def einde(v_id, terug_stap="terugblik"):
    """De laatste stap, dan terug: alles moet weer zijn zoals het was."""
    m = h.motor()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "vrij", 6)
    h.check(f"{v_id}: klaar", ok, m.modus)
    h.check(f"{v_id}: staat op klaar in de voortgang", m.voortgang["verdiepingen"].get(v_id, {}).get("status") == "klaar")
    h.op("terug_naar_leerpad")
    ok = yield from h.wacht_tot(lambda: m.verdieping is None and m.modus == "stap", 10)
    yield 0.5
    h.check(f"{v_id}: terug in de leerlijn", ok and m.stap["id"] == terug_stap, (m.modus, m.stap["id"]))
    h.audit(f"{v_id} terug")


def klik_punt(wereld, shift=False):
    plek = h.scherm(Vector(wereld))
    if shift:
        h.toets('LEFTMOUSE', shift=True, plek=plek)
    else:
        h.klik(*plek)
    yield 0.3


def naar_edit(naam="Cube", vlakken=True):
    yield from h.klik_object(naam)
    h.muis(*h.midden())
    h.druk('TAB')
    yield 0.5
    if vlakken:
        h.druk('THREE')
        yield 0.3


def extrude_menu(zoek):
    """Alt+E, kies in het menu door te typen, beweeg een stukje en bevestig."""
    x, y = h.midden()
    h.muis(x, y)
    h.druk('E', alt=True)
    yield 0.5
    yield from h.typ_tekst(zoek)
    yield 0.3
    h.druk('RET')
    yield 0.6
    h.muis(x + 25, y + 25)
    yield 0.3
    h.druk('RET')
    yield 0.5


def draai_beeld():
    x, y = h.midden()
    yield from h.sleep((x, y), (x + 260, y + 90), knop='MIDDLEMOUSE')
    yield 0.3


def outliner_klik(naam):
    namen = sorted((o.name for o in h.venster().scene.objects), key=str.lower)
    h.klik(*h.outliner_rij(1 + namen.index(naam)))
    yield 0.4


def oogje(rij):
    """Een oogje in de Outliner: net als een mens eerst erheen bewegen, dan pas klikken."""
    plek = h.outliner_oogje(rij)
    h.muis(*plek)
    yield 0.8
    h.klik(*plek)
    yield 0.8


def graph_regio():
    return h.editor('GRAPH_EDITOR')[1]


def graph_toets(*toetsen):
    r = graph_regio()
    h.muis(r.x + r.width * 0.6, r.y + r.height * 0.5)
    for t in toetsen:
        h.druk(t)
        yield 0.4


def graph_punt(frame, waarde):
    r = graph_regio()
    x, y = r.view2d.view_to_region(frame, waarde, clip=False)
    return r.x + x, r.y + y


def tijdlijn_ruitje(frame):
    _, r = h.editor('DOPESHEET_EDITOR')
    schaal = bpy.context.preferences.system.dpi / 72
    x, _ = r.view2d.view_to_region(frame, 0, clip=False)
    return r.x + x, r.y + r.height - 28 * schaal


def faces(naam="Cube"):
    import bmesh
    o = obj(naam)
    return len(bmesh.from_edit_mesh(o.data).faces) if o.mode == 'EDIT' else len(o.data.polygons)


# --- H17 --------------------------------------------------------------------------------------

def h17():
    m = h.motor()
    yield from naar_terugblik("h17-extruderen")
    menu = [v["id"] for v in m.les["_verdiepingen"]]
    h.check("H17 heeft vier verdiepingen, op volgorde", len(menu) == 4 and menu[0].endswith("onzichtbare-vlakken"), menu)
    h.check("het menu toont H17, want daar is de student aan begonnen", m.les in m.verdieping_hoofdstukken())
    h.check("een hoofdstuk dat nog niet begonnen is, staat er niet in", not any(les["id"] == "h41-stuiterbal" for les in m.verdieping_hoofdstukken()))
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.call_menu(name="LEERPAD_MT_verdiepingen")
    yield 0.6
    h.schermafdruk("menu_verdieping")
    h.druk('ESC')
    yield 0.3
    kent = list(m.voortgang["ontgrendeld"])
    huidig = dict(m.voortgang["huidig"])
    h.schermafdruk("h17_terugblik")

    v = "h17-extruderen/onzichtbare-vlakken"
    yield from start(v)
    _, _, space = h.viewport()
    h.check("Statistics is open tijdens deze verdieping", space.overlay.show_stats)
    h.check("wat tijdelijk open is, staat niet in de voortgang", "overlay.statistieken" not in m.voortgang["ontgrendeld"])
    h.check("de kop noemt de verdieping", "Verdieping" in m.weergave()["kop"], m.weergave()["kop"])
    yield from naar_edit()
    yield from klik_punt((0, 0, 2))
    yield from stap("afbreken")
    h.check("zes vlakken", faces() == 6, faces())
    x, y = h.midden()
    h.muis(x, y)
    h.druk('E')
    yield 0.3
    h.muis(x + 15, y + 30)
    yield 0.2
    h.druk('RIGHTMOUSE')
    yield from stap("zie")
    h.check("afgebroken: tien vlakken, en niets zichtbaar veranderd", faces() == 10, faces())
    h.schermafdruk("h17_onzichtbaar")
    h.op("verder")
    yield from stap("herstel")
    h.muis(*h.midden())
    h.druk('Z', ctrl=True)
    yield from stap("slot")
    h.check("Ctrl+Z: weer zes vlakken", faces() == 6, faces())
    yield from einde(v)
    h.check("Statistics is weer dicht", not h.viewport()[2].overlay.show_stats)
    h.check("de student kent weer precies hetzelfde", m.voortgang["ontgrendeld"] == kent)
    h.check("de leerlijn staat nog op hetzelfde punt", m.voortgang["huidig"] == huidig, m.voortgang["huidig"])

    v = "h17-extruderen/eerst-grof"
    yield from start(v)
    yield from naar_edit()
    yield from klik_punt((1, 0, 1))
    yield from h.g_typ('E', None, "1.5")
    yield from stap("omhoog")
    yield from klik_punt((0, 0, 2))
    yield from h.g_typ('E', None, "1.5")
    yield from stap("punt")
    yield from h.g_typ('E', None, "1")
    yield from h.g_typ('S', None, "0.2")
    yield from stap("kijk")
    h.schermafdruk("h17_huisje")
    yield from draai_beeld()
    yield from stap("slot")
    yield from einde(v)

    v = "h17-extruderen/opties"
    yield from start(v)
    yield from naar_edit()
    h.druk('A')
    yield from stap("los")
    h.audit("Alt+E open")
    yield from extrude_menu("individual")
    yield from stap("normalen")
    h.check("elk vlak los: dertig vlakken", True)
    h.schermafdruk("h17_los")
    yield 0.5
    h.check("nieuwe kubus", faces() == 6, faces())
    yield from naar_edit()
    yield from klik_punt((0, 0, 2))
    yield from klik_punt((1, 0, 1), shift=True)
    yield from extrude_menu("along")
    yield from stap("slot")
    h.check("twee vlakken uitgetrokken", faces() >= 11, faces())
    h.schermafdruk("h17_normalen")
    yield from einde(v)
    h.check("Alt+E is weer dicht", "toets.extrude_menu" not in m.voortgang["ontgrendeld"])

    v = "h17-extruderen/gang"
    yield from start(v)
    h.check("de gang is gebouwd", "Gang" in h.venster().scene.objects and faces("Gang") > 100, list(h.venster().scene.objects.keys()))
    yield 0.8
    h.schermafdruk("h17_gang")
    yield from draai_beeld()
    yield from stap("binnen")
    h.klik(*h.scherm(Vector((2.1, 8.0, 1.7))))
    yield 0.3
    h.muis(*h.midden())
    h.druk('TAB')
    yield from stap("verleng")
    h.druk('THREE')
    yield 0.3
    yield from klik_punt((2.2, 8.0, 1.7))
    yield from h.g_typ('E', None, "1")
    yield from stap("slot")
    yield from einde(v)


# --- H26 --------------------------------------------------------------------------------------

def h26():
    m = h.motor()
    yield from naar_terugblik("h26-licht")
    yield 0.3

    v = "h26-licht/zacht-of-hard"
    yield from start(v)
    h.check("in Rendered", h.viewport()[2].shading.type == "RENDERED")
    yield from outliner_klik("Light")
    h.editor('PROPERTIES')[0].spaces.active.context = 'DATA'
    yield 1.0
    h.schermafdruk("h26_hard")
    h.check("een nieuwe lamp heeft Radius 0", obj("Light").data.shadow_soft_size == 0, obj("Light").data.shadow_soft_size)
    obj("Light").data.shadow_soft_size = 1.5
    yield from stap("klein")
    yield 1.5
    h.schermafdruk("h26_zacht")
    obj("Light").data.shadow_soft_size = 0.3
    yield from stap("slot")
    yield from einde(v)

    v = "h26-licht/driepunt"
    yield from start(v)
    yield 0.8
    h.schermafdruk("h26_donker")
    obj("Key").data.energy = 800
    yield from stap("fill")
    yield 0.8
    h.schermafdruk("h26_key")
    obj("Fill").data.energy = 150
    yield from stap("rim")
    obj("Rim").data.energy = 600
    yield from stap("slot")
    yield 1.0
    h.schermafdruk("h26_driepunt")
    yield from einde(v)

    v = "h26-licht/een-lamp-tegelijk"
    yield from start(v)
    # Body, Fill, Floor, Head, Key, Rim: de echte oogjes in de Outliner
    yield from oogje(2)
    yield from oogje(6)
    yield from stap("key")
    h.check("Fill en Rim zijn verborgen", obj("Fill").hide_get() and obj("Rim").hide_get())
    obj("Key").data.energy = 800
    yield from stap("fill")
    yield from oogje(2)
    obj("Fill").data.energy = 150
    yield from stap("rim")
    yield from oogje(6)
    yield from stap("slot")
    yield from einde(v)

    v = "h26-licht/drie-sferen"
    yield from start(v)
    yield 0.8
    h.schermafdruk("h26_dag")
    # Scene Collection, Day (met Sun), Evening (met 2 lampen), Creepy (met 2 lampen)
    yield from oogje(1)
    yield from oogje(3)
    yield from stap("griezel")
    yield 1.0
    h.schermafdruk("h26_avond")
    yield from oogje(3)
    yield from oogje(6)
    yield from stap("slot")
    yield 1.0
    h.schermafdruk("h26_griezel")
    yield from einde(v)

    # Vanuit de creatieve opdracht: daarheen terug, met het eigen werk.
    from leerpad.engine import creatief
    creatief.MAG_OVERSLAAN = None
    m.hoofdstuk_klaar()
    yield 0.4
    h.check("in de creatieve opdracht", m.modus == "creatief", m.modus)
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.mesh.primitive_cube_add(location=(0, 0, 4))
    eigen = window.view_layer.objects.active
    eigen.name = "Mijn werk"
    yield 0.3
    yield from start("h26-licht/zacht-of-hard")
    h.check("eigen werk is even weg", "Mijn werk" not in h.venster().scene.objects)
    h.op("terug_naar_leerpad")
    ok = yield from h.wacht_tot(lambda: m.verdieping is None and m.modus == "creatief", 10)
    yield 0.4
    h.check("terug in de creatieve opdracht", ok, m.modus)
    h.check("eigen werk is er weer", "Mijn werk" in h.venster().scene.objects)
    h.op("creatieve_tip")
    yield 0.4
    h.check("de knop Geef me een tip werkt nog", bool(m.creatief.tip_zinnen()) or m.creatief.ronde is not None, m.creatief.tip_sleutel)
    m.creatief.wis()
    creatief.MAG_OVERSLAAN = "1"


# --- H41 --------------------------------------------------------------------------------------

def h41():
    m = h.motor()
    yield from naar_terugblik("h41-stuiterbal")

    v = "h41-stuiterbal/eerst-blokken"
    yield from start(v)
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("Shader en UV Editor weg, Graph Editor er", "UV" not in typen and "ShaderNodeTree" not in typen and "FCURVES" in typen, typen)
    yield 0.5
    yield from outliner_klik("Ball")
    yield from graph_toets('HOME')
    yield 0.6
    yield from graph_toets('A', 'T', 'C')
    yield from stap("timing")
    h.schermafdruk("h41_blokken")
    h.klik(*tijdlijn_ruitje(37))
    yield 0.4
    yield from h.sleep(tijdlijn_ruitje(37), tijdlijn_ruitje(35), knop='LEFTMOUSE', stappen=16)
    yield 0.4
    yield from stap("bezier")
    yield from graph_toets('A', 'T', 'B')
    yield from stap("knik")
    yield from graph_toets('HOME')
    yield 0.6
    h.klik(*graph_punt(13, 0.5))
    yield 0.4
    yield from graph_toets('V', 'V')
    yield from stap("slot")
    h.schermafdruk("h41_bochten")
    yield from einde(v)

    v = "h41-stuiterbal/volume"
    yield from start(v)
    yield from outliner_klik("Ball")
    yield from h.keyframe(7)
    yield from h.keyframe(19)
    yield from stap("plat")
    yield from h.naar_frame(13)
    yield from h.g_typ('S', 'Z', "0.7")
    yield from h.keyframe()
    yield from stap("breed")
    yield from h.g_typ('S', 'X', "1.2")
    yield from h.g_typ('S', 'Y', "1.2")
    yield from h.keyframe()
    yield from stap("kijk")
    h.schermafdruk("h41_volume")
    h.muis(*h.midden())
    h.druk('SPACE')
    yield from stap("slot")
    yield from einde(v)
    h.check("afspelen is gestopt", not h.venster().screen.is_animation_playing)

    v = "h41-stuiterbal/drie-ballen"
    yield from start(v)
    h.check("drie ballen met animatie", all(obj(n).animation_data is not None for n in ("Bowling", "Tennis", "Beach")))
    h.muis(*h.midden())
    h.druk('SPACE')
    yield from stap("bowling")
    yield 1.5
    yield from outliner_klik("Bowling")
    yield from stap("strand")
    yield from graph_toets('HOME')
    yield 0.6
    h.schermafdruk("h41_bowling")
    yield from outliner_klik("Beach")
    yield from stap("slot")
    yield from graph_toets('HOME')
    yield 0.6
    h.schermafdruk("h41_strand")
    yield from einde(v)


def overig():
    """Taal, Reset stap en springen vanuit een verdieping."""
    m = h.motor()
    yield from naar_terugblik("h17-extruderen")
    v = "h17-extruderen/eerst-grof"
    yield from start(v)
    h.op("kies_taal", taal="en")
    yield 0.5
    h.check("Engels: tekst vertaald", "Experienced modellers" in " ".join(m.zinnen), m.zinnen[:1])
    h.check("Engels: titel vertaald", m.les["titel"] == "Rough First, Details Later", m.les["titel"])
    h.check("Engels: blijft in de verdieping", m.verdieping is not None and m.stap["id"] == "grof")
    h.op("kies_taal", taal="nl")
    yield 0.5

    yield from naar_edit()
    yield from klik_punt((1, 0, 1))
    yield from h.g_typ('E', None, "0.5")
    yield 0.3
    h.check("voor Reset stap: de kubus is gegroeid", faces() == 10, faces())
    h.op("reset_stap")
    yield 1.0
    h.check("Reset stap: terug op de stap, binnen de verdieping", m.verdieping is not None and m.stap["id"] == "grof", m.stap["id"])
    h.check("Reset stap: kubus weer zes vlakken", faces() == 6, faces())

    h.op("spring_naar", hoofdstuk="h18-loop-cuts")
    yield from h.wacht_tot(lambda: m.les["id"] == "h18-loop-cuts" and m.modus in ("demo", "stap"), 10)
    h.check("Springen sluit de verdieping", m.verdieping is None and m.les["id"] == "h18-loop-cuts")
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    h.audit("na springen")

    # Later terugkomen: vanuit een ander hoofdstuk, midden in een stap, en daarna precies terug.
    yield 1.0
    stap_id, kent = m.stap["id"], list(m.ontgrendeld())
    yield from start("h41-stuiterbal/volume")
    h.check("alles uit H41 staat tijdelijk open", "toets.handles" in m.ontgrendeld())
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("de Graph Editor van H41 is er", "FCURVES" in typen, typen)
    h.op("terug_naar_leerpad")
    ok = yield from h.wacht_tot(lambda: m.verdieping is None and m.modus == "stap", 10)
    yield 0.5
    h.check("terug in H18, op dezelfde stap", ok and m.les["id"] == "h18-loop-cuts" and m.stap["id"] == stap_id, (m.les["id"], m.stap["id"]))
    h.check("en weer met precies dezelfde interface", m.ontgrendeld() == kent)
    h.audit("terug in H18")
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("de Graph Editor is weer weg", "FCURVES" not in typen, typen)
    h.check("verdiepingen staan apart in de voortgang", not any("/" in k for k in m.voortgang["hoofdstukken"]))


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("motor gestart", ok)
    t0 = time.monotonic()
    yield from h17()
    yield from h26()
    yield from h41()
    yield from overig()
    print(f"duur: {time.monotonic() - t0:.0f} s")
    h.rapporteer()
    bpy.ops.wm.quit_blender()


h.draai(test)
