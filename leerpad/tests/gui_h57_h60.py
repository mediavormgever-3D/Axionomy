# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H57–H60: Eevee en Cycles, compositing, de Video Editor en exporteren.

Begint met de voortgang na H56. Echt met muis en toetsenbord: F12 en Ctrl+F12 (ook met Cycles), Shift+A
met zoeken, een node op een lijn, klikken op clips, G, K en X in de Video Editor. Direct gezet (en zo
genoemd): keuzes en getallen in de Properties-editor en in nodes, bestanden kiezen en bewaren, en de
export-vensters (gesimuleerde klikken in een bestandsvenster worden geen dubbelklik).
"""

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_
GO = "NodeGroupOutput"
AFBEELDINGEN = h.UITVOER / "afbeeldingen"


def bewaar_render(naam):
    pad = AFBEELDINGEN / naam
    bpy.data.images["Render Result"].save_render(str(pad))
    return pad


def f12(m, max_s=120):
    """F12 in de viewport, en wachten tot de render echt klaar is."""
    m.omg.gebeurtenissen.discard("render")
    h.muis(*h.midden())
    h.druk('F12')
    ok = yield from h.wacht_tot(lambda: "render" in m.omg.gebeurtenissen, max_s)
    yield 0.5
    return ok


def sluit_render_vensters():
    wm = bpy.context.window_manager
    for window in list(wm.windows)[1:]:
        with bpy.context.temp_override(window=window):
            bpy.ops.wm.window_close()
    yield 0.8


def node(boom, soort):
    return next(n for n in boom.nodes if n.bl_idname == soort)


def op_lijn(naam, links, rechts):
    van, naar = h.node_plek(links, 33, rechts=True), h.node_plek(rechts, 33)
    yield from h.shader_toevoegen(naam, plek=((van[0] + naar[0]) / 2, (van[1] + naar[1]) / 2))
    yield 0.6


def uit_elkaar(boom, *soorten):
    for i, soort in enumerate(soorten):
        node(boom, soort).location = (i * 300, 0)
    yield 0.2
    h.shader_toets('HOME')
    yield 0.6


def h57():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("tab", "h57-eevee-en-cycles")
    h.check("Demo ▸ Tab", ok)
    yield 1.5
    h.check("Render Engine staat op Eevee", bpy.context.scene.render.engine == 'BLENDER_EEVEE', bpy.context.scene.render.engine)
    h.check("Cycles begint veilig: hooguit 128 samples, hooguit een minuut",
            bpy.context.scene.cycles.samples <= 128 and 0 < bpy.context.scene.cycles.time_limit <= 60)
    yield from h.tab('RENDER')
    ok = yield from h.wacht_op_stap("eevee")
    h.check("Tab Render (direct) ▸ Eevee", ok)
    h.schermafdruk("h57_tab")
    h.audit("H57 eevee")
    h.muis(*h.midden())
    h.druk('F12')
    ok = yield from h.wacht_op_stap("cycles", max_s=120)
    h.check("F12 met Eevee ▸ Cycles", ok)
    eevee = bewaar_render("eevee.png")
    yield from sluit_render_vensters()
    bpy.context.scene.render.engine = 'CYCLES'
    ok = yield from h.wacht_op_stap("samples")
    h.check("Render Engine: Cycles (direct) ▸ Samples", ok)
    yield 0.5
    h.schermafdruk("h57_cycles_tab")
    bpy.context.scene.cycles.samples = 64
    ok = yield from h.wacht_op_stap("vergelijken")
    h.check("Max Samples 64 (direct) ▸ Vergelijken", ok)
    yield 0.5
    h.muis(*h.midden())
    h.druk('F12')
    ok = yield from h.wacht_op_stap("eindopdracht", "h57-eevee-en-cycles", 150)
    h.check("F12 met Cycles ▸ Eindopdracht", ok)
    cycles = bewaar_render("cycles.png")
    h.check("Cycles geeft echt een ander beeld dan Eevee", eevee.read_bytes() != cycles.read_bytes())
    h.schermafdruk("h57_render_cycles")
    yield from sluit_render_vensters()
    bpy.context.scene.cycles.samples = 16
    ok = yield from f12(m, 150)
    h.check("F12 met 16 samples is klaar", ok)
    bewaar_render("cycles-16.png")
    ok = yield from h.wacht_op_stap("terugblik", "h57-eevee-en-cycles", 20)
    h.check("Lage samples, render bewaard ▸ Terugblik", ok)
    yield from sluit_render_vensters()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h58-compositing", 15)
    h.check("H57 klaar ▸ H58", ok)


def h58():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("editor", "h58-compositing")
    h.check("Demo ▸ Editor", ok)
    yield 1.5
    h.check("Bij een nieuw hoofdstuk staat de engine weer op Eevee", bpy.context.scene.render.engine == 'BLENDER_EEVEE', bpy.context.scene.render.engine)
    soorten = {a.ui_type for a in h.venster().screen.areas}
    h.check("Compositor erbij", "CompositorNodeTree" in soorten, soorten)
    boom = bpy.context.scene.compositing_node_group
    h.check("Het schema staat klaar", boom is not None and len(boom.links) == 1)
    h.schermafdruk("h58_compositor")
    h.audit("H58 editor")
    h.muis(*h.midden())
    h.druk('F12')
    ok = yield from h.wacht_op_stap("glare", max_s=120)
    h.check("F12 ▸ Glare", ok)
    zonder = bewaar_render("zonder-glare.png")
    yield from sluit_render_vensters()
    yield from uit_elkaar(boom, "CompositorNodeRLayers", GO)
    yield from op_lijn("glare", node(boom, "CompositorNodeRLayers"), node(boom, GO))
    h.schermafdruk("h58_glare")
    ok = yield from h.wacht_op_stap("kijken")
    h.check("Shift+A ▸ Glare op de lijn ▸ Kijken", ok, [(l.from_node.name, l.from_socket.name, l.to_node.name) for l in boom.links])
    h.muis(*h.midden())
    h.druk('F12')
    ok = yield from h.wacht_op_stap("drempel", max_s=120)
    h.check("F12 met Glare ▸ Drempel", ok)
    met = bewaar_render("met-glare.png")
    h.check("Glare verandert de render echt", zonder.read_bytes() != met.read_bytes(),
            (hashlib.md5(zonder.read_bytes()).hexdigest()[:6], hashlib.md5(met.read_bytes()).hexdigest()[:6]))
    h.schermafdruk("h58_render")
    yield from sluit_render_vensters()
    glare = node(boom, "CompositorNodeGlare")
    glare.inputs["Threshold"].default_value = 0.5
    ok = yield from h.wacht_op_stap("contrast")
    h.check("Threshold 0.5 (direct) ▸ Contrast", ok)
    yield from uit_elkaar(boom, "CompositorNodeRLayers", "CompositorNodeGlare", GO)
    yield from op_lijn("bright", glare, node(boom, GO))
    node(boom, "CompositorNodeBrightContrast").inputs["Contrast"].default_value = 20
    ok = yield from h.wacht_op_stap("eindopdracht", "h58-compositing")
    h.check("Bright/Contrast op de lijn, Contrast 20 (direct) ▸ Eindopdracht", ok, [(l.from_node.name, l.to_node.name) for l in boom.links])
    ok = yield from f12(m)
    h.check("F12 met alle nodes is klaar", ok)
    bewaar_render("eigen-beeld.png")
    ok = yield from h.wacht_op_stap("terugblik", "h58-compositing", 20)
    h.check("Eigen beeld bewaard ▸ Terugblik", ok)
    yield from sluit_render_vensters()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h59-video-editor", 15)
    h.check("H58 klaar ▸ H59", ok)


def strip_plek(strip):
    area, region = h.editor('SEQUENCE_EDITOR')
    midden = (strip.left_handle + strip.right_handle) / 2
    rx, ry = region.view2d.view_to_region(midden, strip.channel + 0.5, clip=False)
    return region.x + rx, region.y + ry


def in_video(fx=0.5, fy=0.5):
    _, region = h.editor('SEQUENCE_EDITOR')
    return region.x + region.width * fx, region.y + region.height * fy


def voeg_clip_toe(naam, frame=1):
    """Shift+A opent het menu; het bestand kiezen gaat direct, zoals bij Image Texture."""
    h.muis(*in_video())
    yield 0.3
    pad = Path(bpy.context.preferences.filepaths.texture_directory) / naam
    h.check(f"{naam} staat in de map Textures", pad.exists(), str(pad))
    h.operator_in('SEQUENCE_EDITOR', bpy.ops.sequencer.movie_strip_add, filepath=str(pad), directory=str(pad.parent) + "\\",
                  files=[{"name": pad.name}], frame_start=frame, channel=1, adjust_playback_rate=False, move_strips=False)
    yield 0.6
    return pad


def h59():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("editor", "h59-video-editor")
    h.check("Demo ▸ Editor", ok)
    yield 1.5
    h.check("Video Editor erbij", h.editor('SEQUENCE_EDITOR')[0] is not None)
    h.schermafdruk("h59_editor")
    h.audit("H59 editor")
    bpy.context.scene.frame_set(24)
    ok = yield from h.wacht_op_stap("clip")
    h.check("Blauwe streep op 24 (direct) ▸ Clip", ok)
    bpy.context.scene.frame_set(1)
    h.audit("H59 clip")
    h.muis(*in_video())
    yield 0.3
    h.toets('A', shift=True, plek=in_video())
    yield 0.8
    h.schermafdruk("h59_menu")
    h.druk('ESC')
    yield 0.4
    yield from voeg_clip_toe("clip-1.mp4")
    ok = yield from h.wacht_op_stap("tweede")
    h.check("Shift+A opent het menu; clip-1 (bestand direct) ▸ Tweede", ok)
    yield from voeg_clip_toe("clip-2.mp4")
    ok = yield from h.wacht_op_stap("schuiven")
    h.check("clip-2 (bestand direct) ▸ Schuiven", ok)
    h.operator_in('SEQUENCE_EDITOR', bpy.ops.sequencer.view_all)
    yield 0.8
    h.schermafdruk("h59_clips")
    clips = sorted(bpy.context.scene.sequence_editor.strips_all, key=lambda s: s.name)
    h.klik(*strip_plek(clips[1]))
    yield 0.5
    h.check("Klik kiest clip-2", clips[1].select, [s.name for s in bpy.context.selected_strips] if hasattr(bpy.context, "selected_strips") else "")
    h.muis(*in_video())
    h.druk('G')
    yield 0.3
    yield from h.typ("50")
    h.druk('RET')
    yield 0.6
    ok = yield from h.wacht_op_stap("knippen")
    h.check("G, 50, Enter ▸ Knippen", ok, [(s.name, s.left_handle, s.right_handle, s.channel) for s in clips])
    h.check("Ctrl+Z blijft mogelijk, de clips staan achter elkaar", clips[0].right_handle <= clips[1].left_handle)
    h.operator_in('SEQUENCE_EDITOR', bpy.ops.sequencer.view_all)
    yield 0.6
    h.klik(*strip_plek(clips[0]))
    yield 0.5
    bpy.context.scene.frame_set(24)
    yield 0.3
    h.muis(*in_video())
    h.druk('K')
    ok = yield from h.wacht_op_stap("weghalen")
    h.check("Streep op 24, K ▸ Weghalen", ok, [(s.name, s.left_handle, s.right_handle) for s in bpy.context.scene.sequence_editor.strips_all])
    yield 0.5
    h.schermafdruk("h59_geknipt")
    alle = bpy.context.scene.sequence_editor.strips_all
    eerste = min(alle, key=lambda s: s.left_handle)
    h.klik(*strip_plek(eerste))
    yield 0.5
    h.muis(*in_video())
    h.druk('X')
    ok = yield from h.wacht_op_stap("eindopdracht", "h59-video-editor")
    h.check("Klik op het eerste stuk, X ▸ Eindopdracht", ok, [s.name for s in alle])
    yield 1.0
    h.muis(*h.midden())
    h.druk('F12', ctrl=True)
    ok = yield from h.wacht_op_stap("terugblik", "h59-video-editor", 150)
    h.check("Ctrl+F12 maakt een video ▸ Terugblik", ok)
    videos = list(AFBEELDINGEN.glob("*.mp4"))
    h.check("De video staat er", bool(videos) and videos[0].stat().st_size > 5000, [(p.name, p.stat().st_size) for p in videos])
    yield from sluit_render_vensters()
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h60-exporteren", 15)
    h.check("H59 klaar ▸ H60", ok)


def exporteer(naam, operator, pad, **kwargs):
    h.operator_in('VIEW_3D', operator, filepath=str(AFBEELDINGEN / pad), **kwargs)
    yield 0.8
    h.check(f"{naam}: het bestand staat er", (AFBEELDINGEN / pad).exists() and (AFBEELDINGEN / pad).stat().st_size > 100)


def h60():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("gltf", "h60-exporteren")
    h.check("Demo ▸ glTF", ok)
    yield 1.5
    h.check("De Video Editor is weer weg", h.editor('SEQUENCE_EDITOR')[0] is None)
    h.check("Knop Export staat in de balk", m.interface.menu.get("LEERPAD_MT_export"))
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.call_menu(name="LEERPAD_MT_export")
    yield 0.8
    h.schermafdruk("h60_menu")
    h.druk('ESC')
    yield 0.4
    h.schermafdruk("h60_balk")
    yield from exporteer("glTF", bpy.ops.export_scene.gltf, "model.glb", export_format='GLB')
    ok = yield from h.wacht_op_stap("fbx")
    h.check("glTF ▸ FBX", ok)
    h.check("Menu heeft nu twee keuzes", len(m.interface.menu.get("LEERPAD_MT_export")) == 2)
    yield from exporteer("FBX", bpy.ops.export_scene.fbx, "model.fbx")
    ok = yield from h.wacht_op_stap("obj")
    h.check("FBX ▸ OBJ", ok)
    yield from exporteer("OBJ", bpy.ops.wm.obj_export, "model.obj")
    ok = yield from h.wacht_op_stap("eindopdracht", "h60-exporteren")
    h.check("OBJ ▸ Eindwerk", ok)
    yield 1.0
    yield from h.menu_zoek('A', "cone", shift=True)
    yield 0.4
    yield from h.g_typ('G', 'X', "3")
    yield from h.menu_zoek('A', "uv sphere", shift=True)
    yield 0.4
    yield from h.g_typ('G', 'Y', "3")
    ok = yield from f12(m)
    h.check("Eindwerk: render is klaar", ok)
    bewaar_render("eindwerk.png")
    yield from sluit_render_vensters()
    yield from exporteer("Eindwerk", bpy.ops.export_scene.gltf, "eindwerk.glb", export_format='GLB')
    ok = yield from h.wacht_op_stap("terugblik", "h60-exporteren", 20)
    h.check("Eigen scene, render en export ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h60_einde")
    h.audit("H60 terugblik")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde", 20)
    h.check("Hoofdstuk 60 klaar: het pakket is uit", ok, m.modus)
    yield 1.0
    h.schermafdruk("einde")
    h.check("Alle hoofdstukken bestaan: 60", len(m.lessen) == 60, len(m.lessen))
    h.check("De voortgang kent H60 als klaar", m.voortgang["hoofdstukken"]["h60-exporteren"]["status"] == "klaar")
    kaarten = sorted(p.name for p in AFBEELDINGEN.glob("*H60*.png"))
    h.check("Er is een voortgangskaart van H60", bool(kaarten), kaarten)


HOOFDSTUKKEN = {"h57-eevee-en-cycles": h57, "h58-compositing": h58, "h59-video-editor": h59, "h60-exporteren": h60}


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
