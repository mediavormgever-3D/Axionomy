# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H38–H44: tijd, keyframes, Graph Editor, animatieprincipes en rigging.

Begint met de voortgang na H37. Echt met muis en toetsenbord: keyframes (I, Alt+I), G/R/S met
getallen, de pijltjes in de tijd, keyframes slepen in de Timeline, A, T en V in de Graph Editor,
Shift+A, Tab en bones maken met E. Direct gezet (en zo genoemd): velden in de Output-tab, Ctrl+P ▸
With Automatic Weights (keuze in een menu) en de knop Pose Mode in de header.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def outliner_klik(naam):
    namen = sorted((o.name for o in h.venster().scene.objects if o.parent is None), key=str.lower)
    h.klik(*h.outliner_rij(1 + namen.index(naam)))
    yield 0.4


def panel_zichtbaar(naam):
    area, region = h.editor('PROPERTIES')
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        return bool(getattr(bpy.types, naam).poll(bpy.context))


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
    """Plek van een keyframe in de Summary-regel van de Timeline (meting: 28 eenheden onder de bovenrand)."""
    _, r = h.editor('DOPESHEET_EDITOR')
    schaal = bpy.context.preferences.system.dpi / 72
    x, _ = r.view2d.view_to_region(frame, 0, clip=False)
    return r.x + x, r.y + r.height - 28 * schaal


def h38():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("afspelen", "h38-tijd")
    h.check("Demo ▸ Afspelen", ok)
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("Shader en UV Editor weg (uit), Timeline erbij", "UV" not in typen and "ShaderNodeTree" not in typen and "TIMELINE" in typen, typen)
    yield 1.0
    h.muis(*h.midden())
    h.druk('SPACE')
    ok = yield from h.wacht_op_stap("tab")
    h.check("Spatie ▸ Output-tab", ok)
    h.muis(*h.midden())
    h.druk('SPACE')
    yield 0.4
    h.audit("H38 tab")
    h.editor('PROPERTIES')[0].spaces.active.context = 'OUTPUT'
    ok = yield from h.wacht_op_stap("einde")
    h.check("Output-tab (direct gezet, als klik) ▸ Einde", ok)
    h.check("Output-tab toont alleen Format en Frame Range",
            panel_zichtbaar("RENDER_PT_format") and panel_zichtbaar("RENDER_PT_frame_range")
            and not panel_zichtbaar("RENDER_PT_output") and not panel_zichtbaar("RENDER_PT_stamp"))
    bpy.context.scene.frame_end = 48
    ok = yield from h.wacht_op_stap("fps")
    h.check("End 48 (direct gezet) ▸ Frame Rate", ok)
    bpy.context.scene.render.fps = 60
    ok = yield from h.wacht_op_stap("eindopdracht", "h38-tijd")
    h.check("60 fps (direct gezet) ▸ Eindopdracht", ok)
    bpy.context.scene.render.fps = 24
    bpy.context.scene.frame_end = 72
    ok = yield from h.wacht_op_stap("terugblik", "h38-tijd")
    h.check("3 seconden op 24 fps ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h39-keyframes-verdiept", 15)
    h.check("H38 klaar ▸ H39", ok)


def h39():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("begin", "h39-keyframes-verdiept")
    h.check("Demo ▸ Begin", ok)
    yield 0.6
    yield from h.klik_object("Cube")
    yield from h.keyframe(1)
    ok = yield from h.wacht_op_stap("draaien")
    h.check("I op frame 1 ▸ Draaien", ok)
    yield from h.naar_frame(24)
    yield from h.g_typ('R', 'Z', "90")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("groeien")
    h.check("Frame 24, R Z 90, I ▸ Groeien", ok)
    yield from h.naar_frame(48)
    yield from h.g_typ('S', None, "2")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("slepen")
    h.check("Frame 48, S 2, I ▸ Slepen", ok)
    h.audit("H39 slepen")
    yield 0.8
    van = tijdlijn_ruitje(48)
    naar = tijdlijn_ruitje(72)
    yield from h.sleep(van, naar, knop='LEFTMOUSE', stappen=16)
    ok = yield from h.wacht_op_stap("weg")
    h.check("Ruitje van frame 48 naar 72 gesleept ▸ Weg", ok)
    yield from h.naar_frame(24)
    h.muis(*h.midden())
    h.druk('I', alt=True)
    yield 0.6
    h.schermafdruk("h39_alt_i")  # Blender vraagt om bevestiging
    h.druk('RET')
    ok = yield from h.wacht_op_stap("eindopdracht", "h39-keyframes-verdiept")
    h.check("Frame 24, Alt+I ▸ Eindopdracht", ok)
    yield 0.6
    yield from h.klik_object("Cube")
    yield from h.keyframe(1)
    yield from h.naar_frame(24)
    yield from h.g_typ('G', 'X', "3")
    yield from h.keyframe()
    yield from h.naar_frame(48)
    yield from h.g_typ('R', 'Z', "90")
    yield from h.keyframe()
    yield from h.naar_frame(72)
    yield from h.g_typ('S', None, "2")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("terugblik", "h39-keyframes-verdiept")
    h.check("Verplaatst, gedraaid en gegroeid in 4 keyframes ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h40-graph-editor", 15)
    h.check("H39 klaar ▸ H40", ok)


def h40():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("editor", "h40-graph-editor")
    h.check("Demo ▸ Graph Editor", ok)
    typen = [a.ui_type for a in h.venster().screen.areas]
    h.check("Graph Editor erbij, zonder header", "FCURVES" in typen and not h.editor('GRAPH_EDITOR')[0].spaces.active.show_region_header, typen)
    h.audit("H40 editor")
    yield 1.0
    yield from outliner_klik("Auto")
    ok = yield from h.wacht_op_stap("kiezen")
    h.check("Auto gekozen ▸ Kiezen", ok)
    yield from graph_toets('HOME')
    yield 0.6
    yield from graph_toets('A')
    ok = yield from h.wacht_op_stap("lineair")
    h.check("Home, A in de Graph Editor ▸ Linear", ok)
    h.schermafdruk("h40_bocht")
    yield from graph_toets('T', 'L')
    ok = yield from h.wacht_op_stap("bezier")
    h.check("T ▸ Linear (echt menu) ▸ Bezier", ok)
    h.schermafdruk("h40_rechte_lijn")
    yield from graph_toets('T', 'B')
    ok = yield from h.wacht_op_stap("eindopdracht", "h40-graph-editor")
    h.check("T ▸ Bezier ▸ Eindopdracht", ok)
    yield from outliner_klik("Robot")
    yield from graph_toets('A', 'T', 'L')
    yield from outliner_klik("Hopper")
    yield from graph_toets('A', 'T', 'C')
    ok = yield from h.wacht_op_stap("terugblik", "h40-graph-editor")
    h.check("Robot Linear, Hopper Constant ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h41-stuiterbal", 15)
    h.check("H40 klaar ▸ H41", ok)


def h41():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("hoog", "h41-stuiterbal")
    h.check("Demo ▸ Hoog", ok)
    yield 1.0
    yield from outliner_klik("Ball")
    yield from h.keyframe(1)
    ok = yield from h.wacht_op_stap("laag")
    h.check("I op frame 1 ▸ Laag", ok)
    yield from h.naar_frame(13)
    yield from h.g_typ('G', 'Z', "-3")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("omhoog")
    h.check("Frame 13, G Z -3, I ▸ Omhoog", ok)
    yield from h.naar_frame(25)
    yield from h.g_typ('G', 'Z', "3")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("knik")
    h.check("Frame 25, G Z 3, I ▸ Knik", ok)
    h.audit("H41 knik")
    yield from graph_toets('HOME')
    yield 0.8
    h.klik(*graph_punt(13, 0.5))
    yield 0.4
    h.schermafdruk("h41_punt")
    yield from graph_toets('V', 'V')
    ok = yield from h.wacht_op_stap("plat")
    h.check("Laagste punt van de blauwe lijn, V ▸ Vector ▸ Plat", ok)
    h.schermafdruk("h41_knik")
    yield from h.naar_frame(13)
    yield from h.g_typ('S', 'Z', "0.7")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("eindopdracht", "h41-stuiterbal")
    h.check("Frame 13, S Z 0.7, I ▸ Eindopdracht", ok)
    yield from h.naar_frame(37)
    yield from h.g_typ('G', 'Z', "-3")
    yield from h.keyframe()
    yield from h.naar_frame(49)
    yield from h.g_typ('G', 'Z', "2")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("terugblik", "h41-stuiterbal")
    h.check("Tweede, lagere stuiter ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h42-anticipatie", 15)
    h.check("H41 klaar ▸ H42", ok)


def h42():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("start", "h42-anticipatie")
    h.check("Demo ▸ Start", ok)
    h.check("Graph Editor weer weg (uit)", all(a.ui_type != 'FCURVES' for a in h.venster().screen.areas))
    yield 1.0
    yield from h.klik_object("Springer")
    yield from h.keyframe(1)
    ok = yield from h.wacht_op_stap("hurken")
    h.check("I op frame 1 ▸ Hurken", ok)
    yield from h.naar_frame(12)
    yield from h.g_typ('S', 'Z', "0.6")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("sprong")
    h.check("Frame 12, S Z 0.6, I ▸ Sprong", ok)
    yield from h.naar_frame(20)
    yield from h.g_typ('S', 'Z', "1.8")
    yield from h.g_typ('G', 'Z', "3")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("landen")
    h.check("Frame 20, S Z 1.8, G Z 3, I ▸ Landen", ok)
    yield from h.naar_frame(30)
    yield from h.g_typ('G', 'Z', "-3")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("eindopdracht", "h42-anticipatie")
    h.check("Frame 30, G Z -3, I ▸ Eindopdracht", ok)
    yield from h.g_typ('S', 'Z', "0.7")
    yield from h.keyframe()
    yield from h.naar_frame(40)
    yield from h.g_typ('S', 'Z', "1.4")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("terugblik", "h42-anticipatie")
    h.check("Zachte landing en terug op hoogte ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h43-boog-en-naloop", 15)
    h.check("H42 klaar ▸ H43", ok)


def h43():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("begin", "h43-boog-en-naloop")
    h.check("Demo ▸ Begin", ok)
    yield 1.0
    yield from outliner_klik("Ball")
    yield from h.keyframe(1)
    ok = yield from h.wacht_op_stap("top")
    h.check("I op frame 1 ▸ Top", ok)
    yield from h.naar_frame(13)
    yield from h.g_typ('G', 'X', "4")
    yield from h.g_typ('G', 'Z', "3")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("eind")
    h.check("Frame 13, G X 4, G Z 3, I ▸ Eind", ok)
    yield from h.naar_frame(25)
    yield from h.g_typ('G', 'X', "4")
    yield from h.g_typ('G', 'Z', "-3")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("staart")
    h.check("Frame 25, G X 4, G Z -3, I ▸ Staart", ok)
    yield from h.naar_frame(24)
    yield 0.3
    h.schermafdruk("h43_staart")
    # Het midden van de staart, niet zijn draaipunt: dat zit tegen het blok aan.
    plek = obj("Staart").matrix_world @ Vector((0, -0.8, 0))
    h.klik(*h.scherm(plek))
    yield 0.4
    h.check("Staart aangeklikt in de viewport", h.venster().view_layer.objects.active == obj("Staart"))
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("eindopdracht", "h43-boog-en-naloop")
    h.check("Staart, I op frame 24 ▸ Eindopdracht", ok)
    yield from h.naar_frame(32)
    yield from h.g_typ('R', 'X', "45")
    yield from h.keyframe()
    yield from h.naar_frame(44)
    yield from h.g_typ('R', 'X', "-45")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("terugblik", "h43-boog-en-naloop")
    h.check("Staart zwiept na ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h44-rigging", 15)
    h.check("H43 klaar ▸ H44", ok)


def h44():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("toevoegen", "h44-rigging")
    h.check("Demo ▸ Toevoegen", ok)
    h.audit("H44 toevoegen")
    yield 0.6
    yield from h.menu_zoek('A', "armature", shift=True)
    ok = yield from h.wacht_op_stap("botten")
    h.check("Shift+A ▸ Armature (zoeken in het menu) ▸ Botten", ok)
    h.muis(*h.midden())
    h.druk('Z', alt=True)  # X-Ray: de bone zit in de buis
    yield 0.4
    h.druk('TAB')
    yield 0.5
    h.check("Edit Mode op het armature", bpy.context.mode == 'EDIT_ARMATURE', bpy.context.mode)
    h.klik(*h.scherm(Vector((0, 0, 1))))
    yield 0.4
    yield from h.g_typ('E', 'Z', "1.5")
    yield from h.g_typ('E', 'Z', "1.5")
    ok = yield from h.wacht_op_stap("koppelen")
    h.check("Tip aangeklikt, E Z 1.5 en nog eens ▸ Koppelen", ok, len(obj("Armature").data.edit_bones) if obj("Armature").mode == 'EDIT' else None)
    h.schermafdruk("h44_botten")
    h.muis(*h.midden())
    h.druk('TAB')
    yield 0.5
    # Direct gezet: de selectie en de keuze in het menu Ctrl+P (With Automatic Weights).
    window = h.venster()
    arm, buis = obj("Armature"), obj("Arm")
    for o in window.scene.objects:
        o.select_set(o in (arm, buis))
    window.view_layer.objects.active = arm
    area, region, _ = h.viewport()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    ok = yield from h.wacht_op_stap("pose")
    h.check("Ctrl+P ▸ With Automatic Weights (direct gezet) ▸ Pose", ok, len(buis.vertex_groups))
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        bpy.ops.object.mode_set(mode='POSE')
    ok = yield from h.wacht_op_stap("buigen")
    h.check("Knop Pose Mode (direct gezet) ▸ Buigen", ok)
    h.audit("H44 buigen")
    h.klik(*h.scherm(Vector((0, 0, 3.2))))
    yield 0.4
    yield from h.g_typ('R', 'X', "40")
    ok = yield from h.wacht_op_stap("eindopdracht", "h44-rigging")
    h.check("Bovenste bone, R X 40: de buis buigt ▸ Eindopdracht", ok)
    yield 0.6
    h.schermafdruk("h44_gebogen")
    yield from h.keyframe(1)
    yield from h.naar_frame(24)
    yield from h.g_typ('R', 'X', "-80")
    yield from h.keyframe()
    yield from h.naar_frame(48)
    yield from h.g_typ('R', 'X', "80")
    yield from h.keyframe()
    ok = yield from h.wacht_op_stap("terugblik", "h44-rigging")
    h.check("Drie keyframes in Pose Mode ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 44, 20)
    h.check("H44 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*H44*.png"))
    h.check("Voortgangskaart H44 gemaakt", bool(kaarten), kaarten)


HOOFDSTUKKEN = {"h38-tijd": h38, "h39-keyframes-verdiept": h39, "h40-graph-editor": h40, "h41-stuiterbal": h41,
                "h42-anticipatie": h42, "h43-boog-en-naloop": h43, "h44-rigging": h44}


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
