# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H29–H33: materialen, de Shader Editor, Image Texture en procedurele textures.

Begint met de voortgang na H28. Knoppen en velden in de Properties-editor en in nodes zet de test
direct (dat staat in de naam van de controle). Echt met de muis en het toetsenbord: Shift+A in de
Shader Editor (zoeken door te typen), een node kiezen en verslepen, zoomen, Home, en nodes
verbinden of losmaken door van socket naar socket te slepen.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def outliner_klik(naam):
    namen = sorted((o.name for o in h.venster().scene.objects), key=str.lower)
    h.klik(*h.outliner_rij(1 + namen.index(naam)))
    yield 0.4


def eigenschappen_tab(tab):
    area, _ = h.editor('PROPERTIES')
    area.spaces.active.context = tab


def panel_zichtbaar(naam):
    """Zou de Properties-editor dit panel nu tekenen? (zijn poll, met het filter erin)"""
    area, region = h.editor('PROPERTIES')
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        return bool(getattr(bpy.types, naam).poll(bpy.context))


def nieuw_materiaal(naam):
    """Als klik op New in de Material-tab: material.new, en het nieuwe materiaal op het object."""
    voor = set(bpy.data.materials.keys())
    h.operator_in('PROPERTIES', bpy.ops.material.new)
    nieuw = next(m for m in bpy.data.materials if m.name not in voor)
    obj(naam).active_material = nieuw
    return nieuw


def bsdf(naam):
    return obj(naam).active_material.node_tree.nodes["Principled BSDF"]


def node(naam, soort):
    return next(n for n in obj(naam).active_material.node_tree.nodes if n.bl_idname == soort)


def zet(naam, invoer, waarde, soort="ShaderNodeBsdfPrincipled"):
    node(naam, soort).inputs[invoer].default_value = waarde


def home():
    h.shader_toets('HOME')
    yield 0.8


def verbind(van, rij_van, naar, rij_naar):
    """Echt slepen van een uitgang (rechts) naar een ingang (links)."""
    yield from h.sleep(h.node_plek(van, rij_van, rechts=True), h.node_plek(naar, rij_naar), knop='LEFTMOUSE', stappen=16)
    yield 0.5


def zet_neer(nieuw, naast, dx):
    """Een net toegevoegde node naast een andere zetten (plek direct gezet), daarna Home."""
    nieuw.location = (naast.location.x + dx, naast.location.y)
    yield from home()


# --- H29 -------------------------------------------------------------------------------------

def h29():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("tab", "h29-materiaal")
    h.check("Demo ▸ Tab", ok)
    h.check("Hoofdstuk begint in Solid", h.viewport()[2].shading.type == 'SOLID', h.viewport()[2].shading.type)
    h.check("Bol, kubus en cilinder hebben een UV-map", all(obj(n).data.uv_layers for n in ("Sphere", "Cube", "Cylinder")))
    h.audit("H29 tab")
    yield from h.klik_object("Sphere")
    eigenschappen_tab('MATERIAL')
    ok = yield from h.wacht_op_stap("nieuw")
    h.check("Bol aangeklikt, Material-tab (direct gezet, als klik op de tab) ▸ New", ok)
    h.check("Material-tab toont alleen de leerpad-panels",
            panel_zichtbaar("LEERPAD_PT_materiaal") and not panel_zichtbaar("EEVEE_MATERIAL_PT_context_material")
            and not panel_zichtbaar("EEVEE_MATERIAL_PT_surface") and not panel_zichtbaar("MATERIAL_PT_viewport"))
    nieuw_materiaal("Sphere")
    ok = yield from h.wacht_op_stap("preview")
    h.check("New (operator, als klik) ▸ Material Preview", ok)
    h.check("Surface-panel zichtbaar zodra er een materiaal is", panel_zichtbaar("LEERPAD_PT_oppervlak"))
    h.viewport()[2].shading.type = 'MATERIAL'
    ok = yield from h.wacht_op_stap("kleur")
    h.check("Material Preview (direct gezet, als klik) ▸ Base Color", ok)
    h.check("Surface toont alleen Base Color", m.interface.invoer == {"ShaderNodeBsdfPrincipled": {"Base Color"}},
            m.interface.invoer)
    zet("Sphere", "Base Color", (0.8, 0.05, 0.05, 1.0))
    ok = yield from h.wacht_op_stap("eindopdracht", "h29-materiaal")
    h.check("Base Color rood (direct gezet) ▸ Eindopdracht", ok)
    for naam, kleur in (("Cube", (0.05, 0.2, 0.8)), ("Cylinder", (0.1, 0.6, 0.1)), ("Floor", (0.9, 0.75, 0.3))):
        yield from outliner_klik(naam)
        nieuw_materiaal(naam)
        zet(naam, "Base Color", (*kleur, 1.0))
        yield 0.3
    ok = yield from h.wacht_op_stap("terugblik", "h29-materiaal")
    h.check("Kubus, cilinder en vloer elk een eigen kleur ▸ Terugblik", ok)
    yield 0.8
    h.schermafdruk("h29_kleuren")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h30-glans-en-metaal", 15)
    h.check("H29 klaar ▸ H30", ok)


# --- H30 -------------------------------------------------------------------------------------

def h30():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("glanzend", "h30-glans-en-metaal")
    h.check("Demo ▸ Glanzend", ok)
    h.check("Hoofdstuk begint in Material Preview", h.viewport()[2].shading.type == 'MATERIAL')
    h.check("Demo opgeruimd: geen demo-materialen meer", not [mm for mm in bpy.data.materials if mm.name.startswith("Demo")])
    h.audit("H30 glanzend")
    yield from outliner_klik("Plastic")
    eigenschappen_tab('MATERIAL')
    zet("Plastic", "Roughness", 0.1)
    ok = yield from h.wacht_op_stap("dof")
    h.check("Plastic Roughness 0,1 (direct gezet) ▸ Dof", ok)
    yield from outliner_klik("Rubber")
    zet("Rubber", "Roughness", 0.9)
    ok = yield from h.wacht_op_stap("metaal")
    h.check("Rubber Roughness 0,9 ▸ Metaal", ok)
    h.check("Surface toont Base Color, Metallic en Roughness",
            m.interface.invoer.get("ShaderNodeBsdfPrincipled") == {"Base Color", "Roughness", "Metallic"},
            m.interface.invoer)
    yield from outliner_klik("Metal")
    zet("Metal", "Metallic", 1.0)
    ok = yield from h.wacht_op_stap("spiegel")
    h.check("Metal Metallic 1 ▸ Spiegel", ok)
    zet("Metal", "Roughness", 0.05)
    ok = yield from h.wacht_op_stap("eindopdracht", "h30-glans-en-metaal")
    h.check("Metal Roughness 0,05 ▸ Eindopdracht", ok)
    zet("Metal", "Base Color", (1.0, 0.7, 0.25, 1.0))
    zet("Metal", "Roughness", 0.25)
    zet("Plastic", "Base Color", (0.1, 0.5, 0.9, 1.0))
    zet("Rubber", "Base Color", (0.3, 0.6, 0.2, 1.0))
    ok = yield from h.wacht_op_stap("terugblik", "h30-glans-en-metaal")
    h.check("Goud, blauw plastic en groen rubber ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h30_goud")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h31-shader-editor", 15)
    h.check("H30 klaar ▸ H31", ok)


# --- H31 -------------------------------------------------------------------------------------

def h31():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("editor", "h31-shader-editor")
    h.check("Demo ▸ Shader Editor", ok)
    area, _ = h.shader_editor()
    h.check("Shader Editor onder de viewport, zonder header, Toolbar en Sidebar",
            area is not None and not area.spaces.active.show_region_header
            and not area.spaces.active.show_region_toolbar and not area.spaces.active.show_region_ui)
    h.check("Timeline staat er nog", any(a.ui_type == 'TIMELINE' for a in h.venster().screen.areas))
    h.audit("H31 editor")
    yield 1.0  # de viewport is net kleiner geworden; direct na het splitsen klopt zijn maat nog niet (F12)
    yield from h.klik_object("Ball")
    h.check("Bol aangeklikt in de (kleinere) viewport", h.venster().view_layer.objects.active == obj("Ball"))
    yield 1.0
    beeld = m.omg.node_beeld
    h.check("Shader Editor past zich aan: nodes direct leesbaar, zonder Home", beeld and beeld[3] - beeld[1] < 1500, beeld)
    yield from home()
    b = bsdf("Ball")
    h.check("Nog geen node gekozen bij het begin", not b.select)
    h.klik(*h.node_plek(b))
    ok = yield from h.wacht_op_stap("verslepen")
    h.check("Klik op de kopregel van Principled BSDF ▸ Verslepen", ok)
    van = h.node_plek(b)
    yield from h.sleep(van, (van[0] - 160, van[1]), knop='LEFTMOUSE')
    ok = yield from h.wacht_op_stap("rondkijken")
    h.check("Node aan de kopregel versleept ▸ Rondkijken", ok, tuple(b.location))
    h.shader_wiel(False, 4)
    ok = yield from h.wacht_op_stap("waarde")
    h.check("Uitzoomen met het wiel (4 tikken) ▸ Waarde in de node", ok, h.motor().omg.node_beeld)
    zet("Ball", "Base Color", (0.9, 0.3, 0.05, 1.0))
    ok = yield from h.wacht_op_stap("los")
    h.check("Base Color in de node (direct gezet) ▸ Los", ok)
    h.audit("H31 los")
    yield from home()
    uit = node("Ball", "ShaderNodeOutputMaterial")
    yield from h.sleep(h.node_plek(uit, 59), h.in_shader(0.95, 0.06), knop='LEFTMOUSE', stappen=16)
    ok = yield from h.wacht_op_stap("vast")
    h.check("Lijn bij Surface weggesleept ▸ Vast", ok)
    yield 0.6
    h.schermafdruk("h31_zonder_oppervlak")
    yield from verbind(b, 33, uit, 59)
    ok = yield from h.wacht_op_stap("toevoegen")
    h.check("Van BSDF naar Surface gesleept ▸ Toevoegen", ok)
    yield from h.shader_toevoegen("emission")
    ok = yield from h.wacht_op_stap("eindopdracht", "h31-shader-editor")
    h.check("Shift+A ▸ Emission (zoeken in het menu) ▸ Eindopdracht", ok,
            [n.bl_idname for n in obj("Ball").active_material.node_tree.nodes])
    em = node("Ball", "ShaderNodeEmission")
    em.location = (uit.location.x, uit.location.y - 220)
    yield from home()
    yield from verbind(em, 33, uit, 59)
    h.check("Emission met Surface verbonden (gesleept)",
            uit.inputs["Surface"].is_linked and uit.inputs["Surface"].links[0].from_node == em)
    zet("Ball", "Color", (1.0, 0.45, 0.1, 1.0), "ShaderNodeEmission")
    zet("Ball", "Strength", 6.0, "ShaderNodeEmission")
    ok = yield from h.wacht_op_stap("terugblik", "h31-shader-editor")
    h.check("Strength 6 (direct gezet) ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h31_gloeiend")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h32-image-texture", 15)
    h.check("H31 klaar ▸ H32", ok)


# --- H32 -------------------------------------------------------------------------------------

def bestandskiezer():
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'FILE_BROWSER':
                return w, a
    return None, None


def h32():
    from leerpad import platform
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("toevoegen", "h32-image-texture")
    h.check("Demo ▸ Toevoegen", ok)
    map_ = platform.texturemap()
    h.check("Textures gekopieerd naar Afbeeldingen\\Blenama4D\\Textures",
            (map_ / "hout.png").exists() and (map_ / "tegels.png").exists(), str(map_))
    yield from h.klik_object("Crate")
    yield from home()
    yield from h.shader_toevoegen("image texture")
    ok = yield from h.wacht_op_stap("openen")
    h.check("Shift+A ▸ Image Texture ▸ Openen", ok)
    beeld = node("Crate", "ShaderNodeTexImage")
    yield from zet_neer(beeld, bsdf("Crate"), -320)
    area, region = h.shader_editor()
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        bpy.ops.image.open('INVOKE_DEFAULT')
    yield 1.5
    fw, fa = bestandskiezer()
    map_open = Path(fa.spaces.active.params.directory.decode()) if fa else None
    h.check("Open start in de map Textures", map_open is not None and map_open.resolve() == map_.resolve(), str(map_open))
    h.audit("H32 bestandskiezer")
    if fa is not None:  # Esc in de bestandskiezer (Screen-keymap, open sinds H27)
        x, y = fa.x + fa.width // 2, fa.y + fa.height // 2
        fw.event_simulate(type='MOUSEMOVE', value='NOTHING', x=x, y=y)
        fw.event_simulate(type='ESC', value='PRESS', x=x, y=y)
        fw.event_simulate(type='ESC', value='RELEASE', x=x, y=y)
    yield 0.8
    h.check("Esc sluit de bestandskiezer", bestandskiezer()[0] is None)
    beeld.image = bpy.data.images.load(str(map_ / "hout.png"))
    ok = yield from h.wacht_op_stap("verbinden")
    h.check("hout.png in de node (direct gezet, als dubbelklik) ▸ Verbinden", ok)
    yield from verbind(beeld, 33, bsdf("Crate"), 55)
    ok = yield from h.wacht_op_stap("eindopdracht", "h32-image-texture")
    h.check("Van Color naar Base Color gesleept ▸ Eindopdracht", ok)
    yield from outliner_klik("Floor")
    yield from home()
    yield from h.shader_toevoegen("image texture")
    vloer = node("Floor", "ShaderNodeTexImage")
    yield from zet_neer(vloer, bsdf("Floor"), -320)
    vloer.image = bpy.data.images.load(str(map_ / "tegels.png"))
    yield from verbind(vloer, 33, bsdf("Floor"), 55)
    ok = yield from h.wacht_op_stap("terugblik", "h32-image-texture")
    h.check("Vloer met tegels.png (gesleept) ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h32_kist")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h33-procedureel", 15)
    h.check("H32 klaar ▸ H33", ok)


# --- H33 -------------------------------------------------------------------------------------

def h33():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("noise", "h33-procedureel")
    h.check("Demo ▸ Noise", ok)
    h.check("Textures van H32 opgeruimd", not [i for i in bpy.data.images if i.users == 0 and i.type == 'IMAGE'])
    yield from h.klik_object("Ball")
    yield from home()
    yield from h.shader_toevoegen("noise texture")
    ok = yield from h.wacht_op_stap("kleur")
    h.check("Shift+A ▸ Noise Texture ▸ Kleur", ok)
    ruis = node("Ball", "ShaderNodeTexNoise")
    yield from zet_neer(ruis, bsdf("Ball"), -320)
    yield from verbind(ruis, 55, bsdf("Ball"), 55)
    ok = yield from h.wacht_op_stap("schaal")
    h.check("Van Color (Noise) naar Base Color gesleept ▸ Schaal", ok)
    zet("Ball", "Scale", 2.5, "ShaderNodeTexNoise")
    ok = yield from h.wacht_op_stap("colorramp")
    h.check("Scale 2,5 (direct gezet) ▸ Color Ramp", ok)
    yield from h.shader_toevoegen("color ramp")
    ok = yield from h.wacht_op_stap("keten")
    h.check("Shift+A ▸ Color Ramp ▸ Keten", ok)
    verloop = node("Ball", "ShaderNodeValToRGB")
    ruis.location = (bsdf("Ball").location.x - 600, bsdf("Ball").location.y)
    yield from zet_neer(verloop, bsdf("Ball"), -300)
    boom = obj("Ball").active_material.node_tree
    boom.links.new(ruis.outputs["Factor"], verloop.inputs["Factor"])
    yield from verbind(verloop, 33, bsdf("Ball"), 55)
    ok = yield from h.wacht_op_stap("kleuren")
    h.check("Factor naar Color Ramp (direct verbonden), Color naar Base Color (gesleept) ▸ Kleuren", ok)
    verloop.color_ramp.elements[0].color = (0.02, 0.01, 0.01, 1.0)
    verloop.color_ramp.elements[1].color = (1.0, 0.3, 0.02, 1.0)
    ok = yield from h.wacht_op_stap("eindopdracht", "h33-procedureel")
    h.check("Lavakleuren (direct gezet) ▸ Eindopdracht", ok)
    h.check("Eindopdracht: verse bol zonder nodes", len(obj("Ball").active_material.node_tree.nodes) == 2)
    boom = obj("Ball").active_material.node_tree
    b = boom.nodes["Principled BSDF"]
    ruis = boom.nodes.new("ShaderNodeTexNoise")
    ruis.inputs["Scale"].default_value = 8.0
    verloop = boom.nodes.new("ShaderNodeValToRGB")
    verloop.color_ramp.elements[0].color = (0.95, 0.95, 0.92, 1.0)
    verloop.color_ramp.elements[1].color = (0.35, 0.4, 0.55, 1.0)
    boom.links.new(ruis.outputs["Factor"], verloop.inputs["Factor"])
    boom.links.new(verloop.outputs["Color"], b.inputs["Base Color"])
    ok = yield from h.wacht_op_stap("terugblik", "h33-procedureel")
    h.check("Marmer (direct gebouwd) ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h33_marmer")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 33, 20)
    h.check("H33 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*H33*.png"))
    h.check("Voortgangskaart H33 gemaakt", bool(kaarten), kaarten)


HOOFDSTUKKEN = {"h29-materiaal": h29, "h30-glans-en-metaal": h30, "h31-shader-editor": h31,
                "h32-image-texture": h32, "h33-procedureel": h33}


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
