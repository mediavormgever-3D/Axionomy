# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H24–H28: shading, camera, licht, eerste render en eerste animatie.

Begint met de voortgang na H23. Renderen (F12) en een video renderen (Ctrl+F12) gebeuren echt.
Knoppen en velden in de header en Properties zet de test direct (dat staat in de naam van de
controle); de bijbehorende sneltoetsen en menu's worden wel echt gebruikt.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def shading(soort):
    h.viewport()[2].shading.type = soort


def outliner_klik(naam):
    namen = sorted((o.name for o in h.venster().scene.objects), key=str.lower)
    h.klik(*h.outliner_rij(1 + namen.index(naam)))
    yield 0.4


def druk_vaak(toets, keer):
    h.muis(*h.midden())
    for _ in range(keer):
        h.druk(toets)
        yield 0.03
    yield 0.2


def naar_frame(frame):
    huidig = bpy.context.scene.frame_current
    if frame > huidig:
        yield from druk_vaak('RIGHT_ARROW', frame - huidig)
    elif frame < huidig:
        yield from druk_vaak('LEFT_ARROW', huidig - frame)


def h24():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("wireframe", "h24-shading")
    h.check("Demo ▸ Wireframe", ok)
    h.audit("H24 wireframe")
    h.check("Shading-knoppen in de header", "shading" in m.interface.header)
    shading('WIREFRAME')
    ok = yield from h.wacht_op_stap("material")
    h.check("Wireframe (direct gezet, als klik) ▸ Material Preview", ok)
    shading('MATERIAL')
    ok = yield from h.wacht_op_stap("rendered")
    h.check("Material Preview ▸ Rendered", ok)
    shading('RENDERED')
    ok = yield from h.wacht_op_stap("solid")
    h.check("Rendered ▸ Solid", ok)
    yield 0.6
    h.schermafdruk("h24_rendered")
    shading('SOLID')
    ok = yield from h.wacht_op_stap("eindopdracht", "h24-shading")
    h.check("Solid ▸ Eindopdracht", ok)
    shading('WIREFRAME')
    yield from outliner_klik("Kern")
    ok = yield from h.wacht_op_stap("terugblik", "h24-shading")
    h.check("Kern in de bol geselecteerd (via de Outliner) ▸ Terugblik", ok)
    shading('SOLID')
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h25-camera", 15)
    h.check("H24 klaar ▸ H25", ok)


def h25():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("camera-object", "h25-camera")
    h.check("Demo ▸ Camera-object", ok)
    yield from outliner_klik("Camera")
    ok = yield from h.wacht_op_stap("cameraview")
    h.check("Camera geselecteerd ▸ Door de camera kijken", ok)
    h.audit("H25 cameraview")
    h.check("Camera- en perspectiefknoppen bij de gizmo", bpy.context.preferences.view.show_navigate_ui)
    yield 0.5
    h.schermafdruk("h25_knoppen")
    h.operator_in('VIEW_3D', bpy.ops.view3d.view_camera)
    ok = yield from h.wacht_op_stap("lens")
    h.check("Camera-view (operator, als klik op het knopje) ▸ Lens", ok)
    obj("Camera").data.lens = 35
    ok = yield from h.wacht_op_stap("eindopdracht", "h25-camera")
    h.check("Focal Length 35 (direct gezet) ▸ Eindopdracht", ok)
    yield from outliner_klik("Camera")
    yield from h.g_typ('R', 'Z', "180")
    ok = yield from h.wacht_op_stap("terugblik", "h25-camera")
    h.check("Camera gedraaid, kubus in beeld ▸ Terugblik", ok)
    yield 0.5
    h.schermafdruk("h25_door_de_camera")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h26-licht", 15)
    h.check("H25 klaar ▸ H26", ok)


def h26():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("rendered", "h26-licht")
    h.check("Demo ▸ Rendered", ok)
    shading('RENDERED')
    ok = yield from h.wacht_op_stap("power")
    h.check("Rendered ▸ Power", ok)
    obj("Light").data.energy = 2000
    ok = yield from h.wacht_op_stap("zon")
    h.check("Power 2000 (direct gezet) ▸ Zon", ok)
    h.audit("H26 zon")
    voor = {o.name for o in h.venster().scene.objects}
    yield from h.menu_zoek('A', "sun", shift=True)
    nieuw = [o.name for o in h.venster().scene.objects if o.name not in voor]
    ok = yield from h.wacht_op_stap("eindopdracht", "h26-licht")
    h.check("Shift+A ▸ Sun (zoeken in het menu) ▸ Eindopdracht", ok, nieuw)
    obj("Light").data.color = (1.0, 0.55, 0.2)
    ok = yield from h.wacht_op_stap("terugblik", "h26-licht")
    h.check("Warme lampkleur ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h26_avond")
    shading('SOLID')
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h27-eerste-render", 15)
    h.check("H26 klaar ▸ H27", ok)


def bewaar_render(naam):
    pad = h.UITVOER / "afbeeldingen" / naam
    bpy.data.images["Render Result"].save_render(str(pad))
    return pad


def h27():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("f12", "h27-eerste-render")
    h.check("Demo ▸ F12", ok)
    h.audit("H27 f12")
    h.muis(*h.midden())
    h.druk('F12')
    ok = yield from h.wacht_op_stap("opslaan", "h27-eerste-render", 120)
    h.check("F12 rendert (nieuw venster) ▸ Opslaan", ok, f"{len(bpy.context.window_manager.windows)} vensters")
    pad = bewaar_render("mijn-render.png")
    ok = yield from h.wacht_op_stap("eindopdracht", "h27-eerste-render")
    h.check("Render bewaard in Afbeeldingen\\Blenama4D (save_render, als Save As) ▸ Eindopdracht", ok and pad.exists())
    yield 1.5
    obj("Light").data.color = (0.4, 0.6, 1.0)
    h.muis(*h.midden())
    h.druk('F12')
    yield from h.wacht_tot(lambda: "render" in m.omg.gebeurtenissen, 120)
    bewaar_render("mijn-tweede-render.png")
    ok = yield from h.wacht_op_stap("terugblik", "h27-eerste-render", 20)
    h.check("Eigen render gemaakt en bewaard ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h28-eerste-animatie", 15)
    h.check("H27 klaar ▸ H28", ok)


def h28():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("timeline", "h28-eerste-animatie")
    tijdlijn = [a for a in h.venster().screen.areas if a.ui_type == 'TIMELINE']
    h.check("Demo ▸ Timeline onderin", ok and len(tijdlijn) == 1)
    h.audit("H28 timeline")
    yield 0.5
    h.schermafdruk("h28_timeline")
    yield from naar_frame(13)
    ok = yield from h.wacht_op_stap("keyframe")
    h.check("Pijltje rechts ▸ frame 13 ▸ Keyframe", ok, bpy.context.scene.frame_current)
    yield from naar_frame(1)
    yield from h.klik_object("Ball")
    h.muis(*h.midden())
    h.druk('I')
    ok = yield from h.wacht_op_stap("tweede-keyframe")
    h.check("I op frame 1 ▸ Tweede keyframe", ok)
    yield from naar_frame(48)
    yield from h.g_typ('G', 'X', "8")
    h.druk('I')
    ok = yield from h.wacht_op_stap("afspelen")
    h.check("Frame 48, G X 8, I ▸ Afspelen", ok)
    h.muis(*h.midden())
    begin = bpy.context.scene.frame_current
    h.druk('SPACE')
    ok = yield from h.wacht_op_stap("video", "h28-eerste-animatie")
    h.check("Spatie speelt af ▸ Video", ok)
    yield 0.8
    h.check("Tijdens het afspelen lopen de frames echt door", bpy.context.scene.frame_current != begin,
            f"{begin} → {bpy.context.scene.frame_current}")
    h.druk('SPACE')
    yield 0.5
    h.muis(*h.midden())
    h.druk('F12', ctrl=True)
    ok = yield from h.wacht_op_stap("eindopdracht", "h28-eerste-animatie", 300)
    video = sorted((h.UITVOER / "afbeeldingen").glob("*.mp4"))
    h.check("Ctrl+F12 rendert een video in Afbeeldingen\\Blenama4D ▸ Eindopdracht", ok and bool(video), [v.name for v in video])
    yield from naar_frame(24)
    yield from h.klik_object("Ball")
    yield from h.g_typ('G', 'Z', "3")
    h.druk('I')
    yield 0.4
    h.muis(*h.midden())
    h.druk('F12', ctrl=True)
    ok = yield from h.wacht_op_stap("terugblik", "h28-eerste-animatie", 300)
    h.check("Stuiterbal met drie keyframes, opnieuw gerenderd ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 28, 20)
    h.check("H28 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*H28*.png"))
    h.check("Voortgangskaart H28 gemaakt", bool(kaarten), kaarten)


HOOFDSTUKKEN = {"h24-shading": h24, "h25-camera": h25, "h26-licht": h26,
                "h27-eerste-render": h27, "h28-eerste-animatie": h28}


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
