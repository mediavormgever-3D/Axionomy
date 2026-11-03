# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H50–H52: Geometry Nodes, instances, bump en normal map.

Begint met de voortgang na H49. Echt met muis en toetsenbord: de editors, Shift+A met zoeken, een node
neerzetten op een lijn, verbinden door te slepen waar de plek van een socket bekend is, Home. Direct
gezet (en zo genoemd): New in de modifier, getallen en keuzes in nodes, een bestand kiezen, en de
lijnen naar een ingang waarvan de hoogte in de node niet gemeten is.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_
GI, GO = "NodeGroupInput", "NodeGroupOutput"


def groep(naam):
    return next(m for m in obj(naam).modifiers if m.type == 'NODES').node_group


def node(boom, soort):
    return next(n for n in boom.nodes if n.bl_idname == soort)


def nieuw_schema(naam):
    """Add Modifier ▸ Geometry Nodes met zoeken, en New (direct)."""
    hoe = yield from h.modifier_toevoegen('NODES', "geometry")
    yield 0.3
    # Zoals de knop New in de modifier: de knop geeft de modifier mee in de context.
    window, ob = h.venster(), obj(naam)
    area, region = h.editor('PROPERTIES')
    mod = next(m for m in ob.modifiers if m.type == 'NODES')
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region, object=ob, modifier=mod):
        bpy.ops.node.new_geometry_node_group_assign()
    yield 0.8
    return hoe


def home():
    h.shader_toets('HOME')
    yield 0.6


def op_lijn(naam, links, rechts, tussen=0.5):
    """Shift+A, zoeken en de node neerzetten: echt op de lijn tussen twee nodes, als dat kan."""
    van = h.node_plek(links, 33, rechts=True)
    naar = h.node_plek(rechts, 33)
    yield from h.shader_toevoegen(naam, plek=(van[0] + (naar[0] - van[0]) * tussen, van[1] + (naar[1] - van[1]) * tussen))
    yield 0.6


def lijn(boom, van, uit, naar, in_):
    boom.links.new(van.outputs[uit], naar.inputs[in_])


def uit_elkaar(boom, *soorten):
    """Nodes netjes naast elkaar (plek direct gezet), zodat de lijnen te raken zijn; daarna Home."""
    for i, soort in enumerate(soorten):
        node(boom, soort).location = (i * 260, 0)
    yield 0.2
    yield from home()


def h50():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("editor", "h50-geometry-nodes")
    h.check("Demo ▸ Editor", ok)
    yield 1.5
    soorten = {a.ui_type for a in h.venster().screen.areas}
    h.check("Geometry Node Editor erbij, Shader Editor weg", "GeometryNodeTree" in soorten and "ShaderNodeTree" not in soorten, soorten)
    yield from h.klik_object("Cube")
    ok = yield from h.wacht_op_stap("modifier")
    h.check("Kubus aangeklikt ▸ Modifier", ok)
    h.audit("H50 modifier")
    hoe = yield from nieuw_schema("Cube")
    ok = yield from h.wacht_op_stap("lezen")
    h.check(f"Add Modifier ▸ Geometry Nodes ({hoe}), New (direct) ▸ Lezen", ok)
    yield 1.0
    h.schermafdruk("h50_schema")
    boom = groep("Cube")
    h.check("Group Input en Group Output staan er", {GI, GO} <= {n.bl_idname for n in boom.nodes})
    h.op("verder")
    ok = yield from h.wacht_op_stap("transform")
    h.check("Verder ▸ Transform", ok)
    yield 0.4
    yield from uit_elkaar(boom, GI, GO)
    yield from op_lijn("transform geometry", node(boom, GI), node(boom, GO))
    h.schermafdruk("h50_op_de_lijn")
    ok = yield from h.wacht_op_stap("waarde")
    h.check("Shift+A, zoeken, neerzetten op de lijn ▸ Waarde", ok, [(l.from_node.name, l.to_node.name) for l in boom.links])
    tf = node(boom, "GeometryNodeTransform")
    tf.inputs["Scale"].default_value = (1, 1, 2)
    ok = yield from h.wacht_op_stap("subdiv")
    h.check("Scale Z 2 (direct) ▸ Subdiv", ok)
    yield 0.4
    h.check("De kubus is echt hoger", obj("Cube").evaluated_get(bpy.context.evaluated_depsgraph_get()).dimensions.z > 3.5)
    yield from uit_elkaar(boom, GI, "GeometryNodeTransform", GO)
    yield from op_lijn("subdivision surface", tf, node(boom, GO))
    sd = node(boom, "GeometryNodeSubdivisionSurface")
    sd.inputs["Level"].default_value = 3
    ok = yield from h.wacht_op_stap("glad")
    h.check("Subdivision Surface op de lijn, Level 3 (direct) ▸ Glad", ok, [(l.from_node.name, l.to_node.name) for l in boom.links])
    yield from uit_elkaar(boom, GI, "GeometryNodeTransform", "GeometryNodeSubdivisionSurface", GO)
    yield from op_lijn("set shade smooth", sd, node(boom, GO))
    ok = yield from h.wacht_op_stap("eindopdracht", "h50-geometry-nodes")
    h.check("Set Shade Smooth op de lijn ▸ Eindopdracht", ok)
    yield 1.0
    h.check("Eindopdracht: de kubus heeft geen modifier meer", len(obj("Cube").modifiers) == 0)
    yield from h.klik_object("Cube")
    yield from nieuw_schema("Cube")
    boom = groep("Cube")
    yield 0.4
    yield from uit_elkaar(boom, GI, GO)
    yield from op_lijn("transform geometry", node(boom, GI), node(boom, GO))
    yield from uit_elkaar(boom, GI, "GeometryNodeTransform", GO)
    yield from op_lijn("subdivision surface", node(boom, "GeometryNodeTransform"), node(boom, GO))
    yield from uit_elkaar(boom, GI, "GeometryNodeTransform", "GeometryNodeSubdivisionSurface", GO)
    yield from op_lijn("set shade smooth", node(boom, "GeometryNodeSubdivisionSurface"), node(boom, GO))
    node(boom, "GeometryNodeTransform").inputs["Scale"].default_value = (1, 1, 3)
    node(boom, "GeometryNodeSubdivisionSurface").inputs["Level"].default_value = 3
    ok = yield from h.wacht_op_stap("terugblik", "h50-geometry-nodes")
    h.check("Recept met drie nodes ▸ Terugblik", ok, [(l.from_node.name, l.to_node.name) for l in boom.links])
    yield 0.5
    h.schermafdruk("h50_pilaar")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h51-instances", 15)
    h.check("H50 klaar ▸ H51", ok)


def h51():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("modifier", "h51-instances")
    h.check("Demo ▸ Modifier", ok)
    yield 1.5
    h.check("Na de demo staan er geen demo-objecten meer", not [o for o in bpy.data.objects if o.name.startswith("Demo-")])
    yield from h.outliner_klik("Ground")
    yield from nieuw_schema("Ground")
    ok = yield from h.wacht_op_stap("punten")
    h.check("Modifier en New op de grond ▸ Punten", ok)
    boom = groep("Ground")
    yield 0.4
    yield from uit_elkaar(boom, GI, GO)
    yield from op_lijn("distribute points on faces", node(boom, GI), node(boom, GO))
    ok = yield from h.wacht_op_stap("dichtheid")
    h.check("Distribute Points on Faces op de lijn ▸ Dichtheid", ok, [(l.from_node.name, l.to_node.name) for l in boom.links])
    dp = node(boom, "GeometryNodeDistributePointsOnFaces")
    dp.inputs["Density"].default_value = 1.0
    ok = yield from h.wacht_op_stap("instance")
    h.check("Density 1 (direct) ▸ Instance", ok)
    yield 0.4
    h.schermafdruk("h51_punten")
    yield from uit_elkaar(boom, GI, "GeometryNodeDistributePointsOnFaces", GO)
    yield from op_lijn("instance on points", dp, node(boom, GO))
    ok = yield from h.wacht_op_stap("kegel")
    h.check("Instance on Points op de lijn ▸ Kegel", ok, [(l.from_node.name, l.from_socket.name, l.to_node.name, l.to_socket.name) for l in boom.links])
    ip = node(boom, "GeometryNodeInstanceOnPoints")
    yield from h.shader_toevoegen("cone", plek=h.in_shader(0.3, 0.15))
    yield 0.6
    co = node(boom, "GeometryNodeMeshCone")
    lijn(boom, co, "Mesh", ip, "Instance")
    ok = yield from h.wacht_op_stap("samen", max_s=10)
    h.check("Shift+A ▸ Cone, lijn naar Instance (direct) ▸ Samen", ok)
    yield 0.4
    ip.inputs["Scale"].default_value = (0.4, 0.4, 0.4)
    yield 0.5
    h.schermafdruk("h51_kegels")
    yield from h.shader_toevoegen("join geometry", plek=h.in_shader(0.75, 0.2))
    yield 0.6
    jg = node(boom, "GeometryNodeJoinGeometry")
    lijn(boom, ip, "Instances", jg, "Geometry")
    lijn(boom, node(boom, GI), 0, jg, "Geometry")
    lijn(boom, jg, "Geometry", node(boom, GO), 0)
    ok = yield from h.wacht_op_stap("eigen")
    h.check("Shift+A ▸ Join Geometry, drie lijnen (direct) ▸ Eigen", ok)
    yield 0.5
    h.schermafdruk("h51_samen")
    yield from h.shader_toevoegen("object info", plek=h.in_shader(0.3, 0.8))
    yield 0.6
    oi = node(boom, "GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = obj("Steen")
    oi.inputs["As Instance"].default_value = True
    lijn(boom, oi, "Geometry", ip, "Instance")
    ok = yield from h.wacht_op_stap("eindopdracht", "h51-instances")
    h.check("Object Info met Steen (direct) ▸ Eindopdracht", ok)
    yield 1.0
    yield from h.outliner_klik("Ground")
    yield from nieuw_schema("Ground")
    boom = groep("Ground")
    yield 0.3
    i, o = node(boom, GI), node(boom, GO)
    for soort in ("GeometryNodeDistributePointsOnFaces", "GeometryNodeInstanceOnPoints", "GeometryNodeJoinGeometry", "GeometryNodeObjectInfo"):
        h.operator_in('NODE_EDITOR', bpy.ops.node.add_node, type=soort)
        yield 0.2
    dp, ip, jg, oi = (node(boom, s) for s in ("GeometryNodeDistributePointsOnFaces", "GeometryNodeInstanceOnPoints", "GeometryNodeJoinGeometry", "GeometryNodeObjectInfo"))
    dp.inputs["Density"].default_value = 1.0
    ip.inputs["Scale"].default_value = (0.3, 0.3, 0.3)
    oi.inputs["Object"].default_value = obj("Steen")
    oi.inputs["As Instance"].default_value = True
    lijn(boom, i, 0, dp, "Mesh")
    lijn(boom, dp, "Points", ip, "Points")
    lijn(boom, oi, "Geometry", ip, "Instance")
    lijn(boom, ip, "Instances", jg, "Geometry")
    lijn(boom, i, 0, jg, "Geometry")
    lijn(boom, jg, "Geometry", o, 0)
    ok = yield from h.wacht_op_stap("terugblik", "h51-instances", 15)
    h.check("Stenenveld (direct opgebouwd) ▸ Terugblik", ok)
    yield 0.5
    h.schermafdruk("h51_stenen")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h52-shader-verdiept", 15)
    h.check("H51 klaar ▸ H52", ok)


def h52():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("ruis", "h52-shader-verdiept")
    h.check("Demo ▸ Ruis", ok)
    yield 1.5
    soorten = {a.ui_type for a in h.venster().screen.areas}
    h.check("Shader Editor erbij, Geometry Node Editor weg", "ShaderNodeTree" in soorten and "GeometryNodeTree" not in soorten, soorten)
    yield from h.klik_object("Ball")
    yield 0.8
    yield from h.shader_toevoegen("noise texture", plek=h.in_shader(0.15, 0.7))
    ok = yield from h.wacht_op_stap("bump")
    h.check("Bol, Shift+A ▸ Noise Texture ▸ Bump", ok)
    h.audit("H52 bump")
    yield from h.shader_toevoegen("bump", plek=h.in_shader(0.15, 0.25))
    ok = yield from h.wacht_op_stap("hoogte")
    h.check("Shift+A ▸ Bump ▸ Hoogte", ok)
    boom = obj("Ball").active_material.node_tree
    ruis, bump, bsdf = node(boom, "ShaderNodeTexNoise"), node(boom, "ShaderNodeBump"), node(boom, "ShaderNodeBsdfPrincipled")
    lijn(boom, ruis, "Factor", bump, "Height")
    ok = yield from h.wacht_op_stap("normaal")
    h.check("Factor naar Height (direct) ▸ Normaal", ok)
    lijn(boom, bump, "Normal", bsdf, "Normal")
    ok = yield from h.wacht_op_stap("sterkte")
    h.check("Normal naar Normal (direct) ▸ Sterkte", ok)
    yield 1.0
    h.schermafdruk("h52_ruw")
    bump.inputs["Strength"].default_value = 0.3
    ok = yield from h.wacht_op_stap("afbeelding")
    h.check("Strength 0.3 (direct) ▸ Afbeelding", ok)
    # Naast de bol, want het midden van de vloer zit eronder, en zeker binnen de viewport.
    _, regio, _ = h.viewport()
    plek = next(p for p in map(h.scherm, ((3, -3, 0), (-3, -3, 0), (3, 3, 0), (-3, 3, 0)))
                if p is not None and regio.x + 80 < p[0] < regio.x + regio.width - 80 and regio.y + 80 < p[1] < regio.y + regio.height - 80)
    h.muis(*plek)
    yield 0.4
    h.schermafdruk("h52_voor_vloer")
    h.klik(*plek)
    yield 0.8
    h.check("Vloer aangeklikt", h.venster().view_layer.objects.active == obj("Floor"))
    yield from h.shader_toevoegen("image texture", plek=h.in_shader(0.15, 0.6))
    yield 0.4
    boom = obj("Floor").active_material.node_tree
    beeld_pad = next(Path(bpy.context.preferences.filepaths.texture_directory).glob("tegels-normal.png"), None)
    h.check("tegels-normal.png staat in de map Textures", beeld_pad is not None, bpy.context.preferences.filepaths.texture_directory)
    afbeelding = node(boom, "ShaderNodeTexImage")
    afbeelding.image = bpy.data.images.load(str(beeld_pad))
    ok = yield from h.wacht_op_stap("gegevens")
    h.check("Image Texture, Open (bestand direct) ▸ Gegevens", ok)
    afbeelding.image.colorspace_settings.name = 'Non-Color'
    ok = yield from h.wacht_op_stap("normalmap")
    h.check("Non-Color (direct) ▸ Normalmap", ok)
    yield from h.shader_toevoegen("normal map", plek=h.in_shader(0.4, 0.2))
    yield 0.4
    nm = node(boom, "ShaderNodeNormalMap")
    lijn(boom, afbeelding, "Color", nm, "Color")
    lijn(boom, nm, "Normal", node(boom, "ShaderNodeBsdfPrincipled"), "Normal")
    ok = yield from h.wacht_op_stap("eindopdracht", "h52-shader-verdiept")
    h.check("Normal Map, twee lijnen (direct) ▸ Eindopdracht", ok)
    yield 1.0
    h.schermafdruk("h52_relief")
    yield from h.shader_toevoegen("image texture", plek=h.in_shader(0.15, 0.9))
    yield 0.4
    tweede = next(n for n in boom.nodes if n.bl_idname == "ShaderNodeTexImage" and n.image is None)
    tweede.image = bpy.data.images.load(str(beeld_pad.with_name("tegels.png")))
    # Viel de node op een lijn, dan zette Blender hem ertussen (zo staat het ook in de hint): netjes terugzetten.
    for link in list(tweede.inputs["Vector"].links):
        boom.links.remove(link)
    lijn(boom, nm, "Normal", node(boom, "ShaderNodeBsdfPrincipled"), "Normal")
    lijn(boom, tweede, "Color", node(boom, "ShaderNodeBsdfPrincipled"), "Base Color")
    ok = yield from h.wacht_op_stap("terugblik", "h52-shader-verdiept")
    h.check("tegels.png op Base Color (direct) ▸ Terugblik", ok)
    yield 1.0
    h.schermafdruk("h52_vloer")
    h.audit("H52 terugblik")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 52, 20)
    h.check("H52 klaar", ok, m.modus)


HOOFDSTUKKEN = {"h50-geometry-nodes": h50, "h51-instances": h51, "h52-shader-verdiept": h52}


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
