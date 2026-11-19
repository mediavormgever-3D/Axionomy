# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 4, Groeien: je naam groeit op uit duizenden objecten. Procedureel, met Geometry Nodes.

Een Geometry Nodes-modifier op de naam: Distribute Points on Faces strooit punten over het
oppervlak, Instance on Points zet op elk punt een object (blokje, munt, kristal, bloem of donut).
Elk object krijgt een eigen draaiing en grootte (Random Value). Het groeien en de golf hangen aan
Scene Time: geen keyframes nodig. De bezoeker verandert de inputs van de modifier, zoals in Blender.
"""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from .. import materialen, naam as naammod
from ..materialen import zet
from ..stappen import Stap
from . import basis

ID = "groeien"
NUMMER = 4
TITEL = "Groeien"
UITLEG = "Geometry Nodes: je naam uit duizenden objecten"
EIND = 120
GROEI_BEGIN = 6
GROEI_EIND = 62
PIEK = 84
VIDEO = True
PIN = "naam"
TABS = {'MODIFIER', 'MATERIAL', 'RENDER'}
EERSTE_TAB = 'MODIFIER'
NAAM_HOOGTE = 1.5

SOORT_ITEMS = [
    ("BLOKJES", "Blokjes", "Speelgoedblokjes in alle kleuren", 'MESH_CUBE', 0),
    ("MUNTEN", "Munten", "Gouden munten", 'SOLO_ON', 1),
    ("KRISTALLEN", "Kristallen", "Glimmende kristallen", 'SHADING_RENDERED', 2),
    ("BLOEMEN", "Bloemen", "Bloemetjes", 'OUTLINER_OB_POINTCLOUD', 3),
    ("DONUTS", "Donuts", "Donuts met glazuur", 'MESH_TORUS', 4),
]
# grootte per soort (in meter) bij Scale 1
BASIS_GROOTTE = {"BLOKJES": 0.07, "MUNTEN": 0.1, "KRISTALLEN": 0.19, "BLOEMEN": 0.17, "DONUTS": 0.21}
# grote objecten minder dicht op elkaar (× Density)
DICHTHEID = {"BLOKJES": 1.0, "MUNTEN": 0.8, "KRISTALLEN": 0.45, "BLOEMEN": 0.5, "DONUTS": 0.2}


def instellingen(sc):
    return sc.cc_groeien


# --- eigenschappen -------------------------------------------------------------------------

def _sok(ng, naam):
    for item in ng.interface.items_tree:
        if getattr(item, "in_out", None) == 'INPUT' and item.name == naam:
            return item.identifier
    raise KeyError(naam)


def zet_inputs(sc):
    """Onze eigenschappen naar de inputs van de Geometry Nodes-modifier."""
    g = instellingen(sc)
    obj = g.naam_obj
    if obj is None:
        return
    mod = obj.modifiers.get("GeometryNodes")
    ng = mod.node_group
    col = bpy.data.collections.get(g.objecten_col)
    vorm = col.objects.get(f"{g.soort.title()} ({g.naam_kort})") if col else None
    # Blender 5: de inputs staan in mod.properties.inputs.<identifier>.value (geen ID-properties meer).
    inputs = mod.properties.inputs
    # Een lange naam heeft kleinere letters: objecten even veel kleiner, en dichter op elkaar.
    m = max(g.maat, 0.2)
    for naam, waarde in (("Object", vorm), ("Density", g.density * DICHTHEID[g.soort] / m ** 2),
                         ("Scale", g.schaal * BASIS_GROOTTE[g.soort] * m),
                         ("Random Rotation", g.draaiing), ("Random Scale", g.toeval), ("Wave", g.golf),
                         ("Seed", g.seed)):
        getattr(inputs, _sok(ng, naam)).value = waarde
    obj.update_tag()
    mod.show_viewport = mod.show_viewport   # modifier opnieuw laten rekenen


def _bij_input(self, context):
    zet_inputs(self.id_data)


class CC_Groeien(bpy.types.PropertyGroup):
    naam_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    objecten_col: bpy.props.StringProperty(options={'HIDDEN'})
    naam_kort: bpy.props.StringProperty(options={'HIDDEN'})
    maat: bpy.props.FloatProperty(default=1.0, options={'HIDDEN'})   # letterhoogte / NAAM_HOOGTE
    soort: bpy.props.EnumProperty(name="Object", items=SOORT_ITEMS, default="BLOKJES", update=_bij_input)
    density: bpy.props.FloatProperty(
        name="Density", description="Hoeveel punten per vierkante meter. Op elk punt komt een object",
        default=380.0, min=20.0, max=3000.0, soft_max=1500.0, step=1000, precision=0, update=_bij_input)
    schaal: bpy.props.FloatProperty(
        name="Scale", description="Hoe groot elk object is", default=1.0, min=0.3, max=3.0, step=10,
        precision=2, update=_bij_input)
    draaiing: bpy.props.FloatProperty(
        name="Random Rotation", description="0 = alles netjes op het oppervlak, 1 = elk object willekeurig gedraaid",
        default=0.2, min=0.0, max=1.0, step=10, precision=2, update=_bij_input)
    toeval: bpy.props.FloatProperty(
        name="Random Scale", description="0 = alles even groot, 1 = heel verschillend",
        default=0.5, min=0.0, max=1.0, step=10, precision=2, update=_bij_input)
    golf: bpy.props.FloatProperty(
        name="Wave", description="Hoe hoog de golf is die door je naam gaat als alles gegroeid is",
        default=0.0, min=0.0, max=0.6, step=5, precision=2, update=_bij_input)
    seed: bpy.props.IntProperty(name="Seed", description="Een ander getal = een andere verdeling",
                                default=0, min=0, max=999, update=_bij_input)


# --- de objecten om te strooien ------------------------------------------------------------

def _kleuren_materiaal(naam, kleuren, **invoer):
    mat, b = materialen.principled(naam, **invoer)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    info = n.new('ShaderNodeObjectInfo')
    r = materialen.ramp(n, kleuren)
    l.new(info.outputs["Random"], r.inputs["Fac"])
    l.new(r.outputs["Color"], b.inputs["Base Color"])
    return mat, b


PASTEL = [(1.0, 0.25, 0.4), (1.0, 0.75, 0.1), (0.15, 0.7, 1.0), (0.4, 0.95, 0.35), (0.75, 0.35, 1.0), (1.0, 0.5, 0.15)]


def _vorm(soort):
    bm = bmesh.new()
    mats = []
    if soort == "BLOKJES":
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.08, segments=2, affect='EDGES')
        mats = [_kleuren_materiaal("Blokje", PASTEL, Roughness=0.3, **{"Coat Weight": 0.6})[0]]
    elif soort == "MUNTEN":
        bmesh.ops.create_cone(bm, segments=40, radius1=0.5, radius2=0.5, depth=0.09, cap_ends=True)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and
                                  abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.5],
                        offset=0.02, segments=2, affect='EDGES')
        mats = [materialen.principled("Munt", **{"Base Color": (1.0, 0.7, 0.22, 1), "Metallic": 1.0, "Roughness": 0.22})[0]]
    elif soort == "KRISTALLEN":
        bmesh.ops.create_cone(bm, segments=6, radius1=0.28, radius2=0.0, depth=0.7, cap_ends=False)
        onder = bmesh.ops.create_cone(bm, segments=6, radius1=0.28, radius2=0.0, depth=0.25, cap_ends=False)
        for v in onder["verts"]:
            v.co.z = -v.co.z - 0.47
        for v in bm.verts:
            v.co.z += 0.12
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
        mat, b = _kleuren_materiaal("Kristal", [(0.45, 0.1, 1.0), (0.05, 0.45, 1.0), (1.0, 0.1, 0.6), (0.1, 1.0, 0.7)],
                                    Roughness=0.08, Metallic=0.3, **{"Transmission Weight": 0.5, "IOR": 1.6,
                                                                     "Emission Strength": 1.4})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        ramp = next(x for x in n if x.type == 'VALTORGB')
        l.new(ramp.outputs["Color"], b.inputs["Emission Color"])
        mat.use_raytrace_refraction = True
        mats = [mat]
    elif soort == "BLOEMEN":
        for i in range(6):
            blad = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.5)
            m = (Matrix.Rotation(i * math.pi / 3, 4, 'Z') @ Matrix.Translation((0.32, 0, 0)) @
                 Matrix.Diagonal((0.42, 0.22, 0.07, 1)))
            bmesh.ops.transform(bm, matrix=m, verts=blad["verts"])
        hart = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.16)
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, 0.03)) @ Matrix.Diagonal((1, 1, 0.6, 1)),
                            verts=hart["verts"])
        hartverts = set(hart["verts"])
        for f in bm.faces:
            f.material_index = 1 if all(v in hartverts for v in f.verts) else 0
        mats = [_kleuren_materiaal("Bloemblad", [(1.0, 0.3, 0.5), (1.0, 1.0, 1.0), (0.6, 0.35, 1.0), (1.0, 0.55, 0.2),
                                                  (0.3, 0.6, 1.0)], Roughness=0.45, **{"Subsurface Weight": 0.3})[0],
                materialen.principled("Hart", **{"Base Color": (1.0, 0.78, 0.05, 1), "Roughness": 0.6})[0]]
    else:  # DONUTS
        groot, klein, nu, nv = 0.36, 0.17, 32, 16
        ringen = []
        for i in range(nu):
            a = 2 * math.pi * i / nu
            ring = []
            for j in range(nv):
                b_ = 2 * math.pi * j / nv
                r = groot + klein * math.cos(b_)
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), klein * math.sin(b_) * 0.85)))
            ringen.append(ring)
        for i in range(nu):
            for j in range(nv):
                f = bm.faces.new((ringen[i][j], ringen[(i + 1) % nu][j], ringen[(i + 1) % nu][(j + 1) % nv],
                                  ringen[i][(j + 1) % nv]))
                f.material_index = 1 if sum(v.co.z for v in f.verts) / 4 > 0.02 else 0
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mats = [materialen.principled("Deeg", **{"Base Color": (0.75, 0.45, 0.2, 1), "Roughness": 0.65})[0],
                _kleuren_materiaal("Glazuur", [(1.0, 0.45, 0.65), (0.35, 0.18, 0.08), (1.0, 0.95, 0.9), (0.5, 0.8, 1.0)],
                                   Roughness=0.2, **{"Coat Weight": 0.8})[0]]
    me = bpy.data.meshes.new(soort.title())
    bm.to_mesh(me)
    bm.free()
    if soort in {"MUNTEN", "BLOKJES"}:
        me.shade_flat()
    else:
        me.shade_smooth()
    for m in mats:
        me.materials.append(m)
    return me


# --- Geometry Nodes ------------------------------------------------------------------------

def _zichtbaar(sokken, naam, soort=None):
    """Socket op naam, alleen de zichtbare (Random Value heeft er per datatype een eigen set)."""
    for s in sokken:
        if s.name == naam and getattr(s, "enabled", True) and not getattr(s, "is_unavailable", False)                 and (soort is None or s.type == soort):
            return s
    raise KeyError(naam)


def _boom(x0, x1, fps):
    ng = bpy.data.node_groups.new("Groeien", 'GeometryNodeTree')
    itf = ng.interface
    itf.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    itf.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    for naam, soort, waarde, laag, hoog in (("Object", 'NodeSocketObject', None, None, None),
                                           ("Density", 'NodeSocketFloat', 380.0, 0.0, 5000.0),
                                           ("Scale", 'NodeSocketFloat', 0.08, 0.0, 2.0),
                                           ("Random Rotation", 'NodeSocketFloat', 0.2, 0.0, 1.0),
                                           ("Random Scale", 'NodeSocketFloat', 0.5, 0.0, 1.0),
                                           ("Wave", 'NodeSocketFloat', 0.0, 0.0, 2.0),
                                           ("Seed", 'NodeSocketInt', 0, 0, 999)):
        s = itf.new_socket(naam, in_out='INPUT', socket_type=soort)
        if waarde is not None:
            s.default_value = waarde
            s.min_value, s.max_value = (int(laag), int(hoog)) if isinstance(waarde, int) else (laag, hoog)
    n, l = ng.nodes, ng.links

    def node(soort, x, y, **kw):
        nd = n.new(soort)
        nd.location = (x, y)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    gin = node('NodeGroupInput', -1400, 0)
    gout = node('NodeGroupOutput', 1200, 0)
    strooi = node('GeometryNodeDistributePointsOnFaces', -1100, 100, distribute_method='RANDOM')
    l.new(gin.outputs["Geometry"], strooi.inputs["Mesh"])
    # Niet op de achterkant: die zie je toch niet (Normal Y < 0,5).
    normaal = node('GeometryNodeInputNormal', -1400, 250)
    nsep = node('ShaderNodeSeparateXYZ', -1300, 250)
    l.new(normaal.outputs[0], nsep.inputs[0])
    voorkant = node('ShaderNodeMath', -1200, 250, operation='LESS_THAN')
    voorkant.inputs[1].default_value = 0.5
    l.new(nsep.outputs["Y"], voorkant.inputs[0])
    l.new(voorkant.outputs[0], strooi.inputs["Selection"])
    l.new(gin.outputs["Density"], strooi.inputs["Density"])
    l.new(gin.outputs["Seed"], strooi.inputs["Seed"])

    info = node('GeometryNodeObjectInfo', -1100, -250, transform_space='ORIGINAL')
    l.new(gin.outputs["Object"], info.inputs["Object"])

    # Richting van het oppervlak (Rotation van Distribute), plus een willekeurige draaiing × Random Rotation.
    rnd_rot = node('FunctionNodeRandomValue', -900, -100, data_type='FLOAT_VECTOR')
    _zichtbaar(rnd_rot.inputs, "Max", 'VECTOR').default_value = (2 * math.pi,) * 3
    l.new(gin.outputs["Seed"], rnd_rot.inputs["Seed"])
    rot_keer = node('ShaderNodeVectorMath', -700, -100, operation='SCALE')
    l.new(_zichtbaar(rnd_rot.outputs, "Value", 'VECTOR'), rot_keer.inputs[0])
    l.new(gin.outputs["Random Rotation"], rot_keer.inputs["Scale"])

    # Grootte: Scale × (1 ± Random Scale) × groei.
    rnd_s = node('FunctionNodeRandomValue', -900, -400, data_type='FLOAT')
    _zichtbaar(rnd_s.inputs, "Min", 'VALUE').default_value = -1.0
    _zichtbaar(rnd_s.inputs, "Max", 'VALUE').default_value = 1.0
    l.new(gin.outputs["Seed"], rnd_s.inputs["Seed"])
    toeval = node('ShaderNodeMath', -700, -400, operation='MULTIPLY_ADD')
    l.new(_zichtbaar(rnd_s.outputs, "Value", 'VALUE'), toeval.inputs[0])
    l.new(gin.outputs["Random Scale"], toeval.inputs[1])
    toeval.inputs[2].default_value = 1.0
    toeval_k = node('ShaderNodeMath', -550, -400, operation='MAXIMUM')
    toeval_k.inputs[1].default_value = 0.15
    l.new(toeval.outputs[0], toeval_k.inputs[0])

    # Groei: een golf van links naar rechts, aan Scene Time (frame).
    tijd = node('GeometryNodeInputSceneTime', -1100, -650)
    front = node('ShaderNodeMapRange', -900, -650)
    front.inputs["From Min"].default_value = GROEI_BEGIN
    front.inputs["From Max"].default_value = GROEI_EIND
    front.inputs["To Min"].default_value = -0.15
    front.inputs["To Max"].default_value = 1.15
    l.new(tijd.outputs["Frame"], front.inputs["Value"])
    pos = node('GeometryNodeInputPosition', -1100, -850)
    sep = node('ShaderNodeSeparateXYZ', -950, -850)
    l.new(pos.outputs[0], sep.inputs[0])
    w = node('ShaderNodeMapRange', -800, -850)
    w.inputs["From Min"].default_value = x0
    w.inputs["From Max"].default_value = x1
    l.new(sep.outputs["X"], w.inputs["Value"])
    verschil = node('ShaderNodeMath', -650, -700, operation='SUBTRACT')
    l.new(front.outputs["Result"], verschil.inputs[0])
    l.new(w.outputs["Result"], verschil.inputs[1])
    groei = node('ShaderNodeMapRange', -500, -700, interpolation_type='SMOOTHERSTEP')
    groei.inputs["From Min"].default_value = 0.0
    groei.inputs["From Max"].default_value = 0.14
    l.new(verschil.outputs[0], groei.inputs["Value"])
    # Een klein beetje 'plop': eerst groter dan normaal, dan terug.
    plop = node('ShaderNodeFloatCurve', -350, -700)
    cv = plop.mapping.curves[0]
    cv.points[0].location = (0.0, 0.0)
    cv.points[1].location = (1.0, 1.0)
    cv.points.new(0.65, 1.22)
    plop.mapping.update()
    l.new(groei.outputs["Result"], plop.inputs["Value"])

    s1 = node('ShaderNodeMath', -350, -400, operation='MULTIPLY')
    l.new(gin.outputs["Scale"], s1.inputs[0])
    l.new(toeval_k.outputs[0], s1.inputs[1])
    s2 = node('ShaderNodeMath', -200, -450, operation='MULTIPLY')
    l.new(s1.outputs[0], s2.inputs[0])
    l.new(plop.outputs[0], s2.inputs[1])

    zet_op = node('GeometryNodeInstanceOnPoints', -100, 100)
    l.new(strooi.outputs["Points"], zet_op.inputs["Points"])
    l.new(info.outputs["Geometry"], zet_op.inputs["Instance"])
    draai = node('FunctionNodeRotateRotation', -350, -100, rotation_space='LOCAL')
    l.new(strooi.outputs["Rotation"], draai.inputs["Rotation"])
    l.new(rot_keer.outputs[0], draai.inputs["Rotate By"])
    l.new(draai.outputs[0], zet_op.inputs["Rotation"])
    l.new(s2.outputs[0], zet_op.inputs["Scale"])

    # Golf als alles gegroeid is: elk object op en neer, met een fase die afhangt van x.
    fase = node('ShaderNodeMath', -500, -1050, operation='MULTIPLY')
    fase.inputs[1].default_value = 2 * math.pi * 1.4
    l.new(w.outputs["Result"], fase.inputs[0])
    t = node('ShaderNodeMath', -500, -1200, operation='MULTIPLY')
    t.inputs[1].default_value = 7.0 / fps
    l.new(tijd.outputs["Frame"], t.inputs[0])
    hoek = node('ShaderNodeMath', -350, -1100, operation='SUBTRACT')
    l.new(fase.outputs[0], hoek.inputs[0])
    l.new(t.outputs[0], hoek.inputs[1])
    sinus = node('ShaderNodeMath', -200, -1100, operation='SINE')
    l.new(hoek.outputs[0], sinus.inputs[0])
    aan = node('ShaderNodeMapRange', -350, -1300)           # golf pas na het groeien
    aan.inputs["From Min"].default_value = GROEI_EIND
    aan.inputs["From Max"].default_value = GROEI_EIND + 12
    l.new(tijd.outputs["Frame"], aan.inputs["Value"])
    hoogte = node('ShaderNodeMath', -50, -1100, operation='MULTIPLY')
    l.new(sinus.outputs[0], hoogte.inputs[0])
    l.new(gin.outputs["Wave"], hoogte.inputs[1])
    hoogte2 = node('ShaderNodeMath', 100, -1100, operation='MULTIPLY')
    l.new(hoogte.outputs[0], hoogte2.inputs[0])
    l.new(aan.outputs["Result"], hoogte2.inputs[1])
    naar = node('ShaderNodeCombineXYZ', 250, -1100)
    l.new(hoogte2.outputs[0], naar.inputs["Z"])
    schuif = node('GeometryNodeTranslateInstances', 250, 100)
    l.new(zet_op.outputs["Instances"], schuif.inputs["Instances"])
    l.new(naar.outputs[0], schuif.inputs["Translation"])
    schuif.inputs["Local Space"].default_value = False

    # De naam zelf blijft als donkere kern zichtbaar, een fractie kleiner.
    kern = node('GeometryNodeTransform', 250, 350)
    kern.inputs["Scale"].default_value = (0.985, 0.6, 0.985)
    l.new(gin.outputs["Geometry"], kern.inputs["Geometry"])
    samen = node('GeometryNodeJoinGeometry', 600, 100)
    l.new(schuif.outputs["Instances"], samen.inputs[0])
    l.new(kern.outputs["Geometry"], samen.inputs[0])
    l.new(samen.outputs[0], gout.inputs["Geometry"])
    return ng


# --- bouwen --------------------------------------------------------------------------------

def bouw(naam):
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, look='AgX - Punchy')
    sc["cc_id"] = ID
    g = instellingen(sc)
    basis.wereldkleur(sc, (0.012, 0.016, 0.035), 1.0)
    sc.eevee.use_raytracing = True

    obj = naammod.naam_mesh(sc, naam, naam, "TitanOne-Regular.ttf", breedte=4.6, hoogte=NAAM_HOOGTE,
                            extrude=0.12, bevel=0.01, spatiering=1.15)
    obj.location = (0, 0, NAAM_HOOGTE / 2 + 0.1)
    kern_mat, _ = materialen.principled("Kern", **{"Base Color": (0.03, 0.03, 0.04, 1), "Roughness": 0.4})
    obj.data.materials.append(kern_mat)
    g.naam_obj = obj
    xs = [v.co.x for v in obj.data.vertices]
    zs = [v.co.z for v in obj.data.vertices]
    g.maat = (max(zs) - min(zs)) / NAAM_HOOGTE

    col = bpy.data.collections.new(f"Objecten {naam}")
    sc.collection.children.link(col)
    g.objecten_col = col.name
    g.naam_kort = naam[:20]
    for soort, *_ in SOORT_ITEMS:
        vorm = bpy.data.objects.new(f"{soort.title()} ({g.naam_kort})", _vorm(soort))
        col.objects.link(vorm)
        vorm.location = (0, 0, -20)
    col.hide_render = True
    sc.view_layers[0].layer_collection.children[col.name].hide_viewport = True

    mod = obj.modifiers.new("GeometryNodes", 'NODES')
    mod.node_group = _boom(min(xs), max(xs), sc.render.fps)

    decor = basis.decor(sc, "Studio", wand=3.5)
    decor_mat, _ = materialen.principled("Studio", **{"Base Color": (0.05, 0.07, 0.16, 1), "Roughness": 0.45})
    decor.data.materials.append(decor_mat)

    # Camera draait langzaam om de naam heen (ouder-Empty met keyframes): dan zie je dat alles 3D is.
    midden = basis.doel(sc, "Kijkpunt", (0.0, 0.0, NAAM_HOOGTE / 2 + 0.3))
    draai = bpy.data.objects.new("Camera-draaipunt", None)
    draai.location = (0, 0, 0)
    sc.collection.objects.link(draai)
    cam = basis.camera(sc, "Camera", (0.0, -7.6, 1.9), midden, lens=38)
    cam.parent = draai
    basis.keyframes(draai, "rotation_euler", [(1, (0, 0, math.radians(-24))), (EIND, (0, 0, math.radians(16)))])
    basis.lamp(sc, "Licht 1", 'AREA', (-3.5, -4.0, 4.5), 900, (1.0, 0.93, 0.85), midden, grootte=3.0)
    basis.lamp(sc, "Licht 2", 'AREA', (4.0, -2.0, 2.0), 260, (0.6, 0.75, 1.0), midden, grootte=3.0)
    basis.lamp(sc, "Rand", 'AREA', (0.5, 3.0, 3.0), 1200, (1.0, 0.55, 0.85), midden, grootte=2.0)
    spot = basis.lamp(sc, "Licht achtergrond", 'SPOT', (0, -0.5, 6.0), 600, (0.35, 0.5, 1.0), None, grootte=0.5)
    spot.data.spot_size = math.radians(80)
    spot.data.spot_blend = 1.0
    spot.rotation_euler = (math.radians(-28), 0, 0)

    zet_inputs(sc)
    return sc


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("Je naam groeit zo op uit honderden blokjes. Druk onderin op ▶ (of op de spatiebalk) en kijk.",
         lambda v: v.afgespeeld(40),
         blender="Geometry Nodes strooit punten over je naam en zet op elk punt een object.",
         markeer={"play"}, tab='MODIFIER'),
    Stap("Waar groeit je naam uit? Kies bij Object: Munten, Kristallen, Bloemen of Donuts.",
         lambda v: v.veranderd("soort"),
         blender="Instance on Points zet een kopie (instance) van één object op elk punt. Dat kost bijna geen geheugen.",
         markeer={"soort"}, tab='MODIFIER'),
    Stap("Zet Density hoger voor meer objecten, of speel met Scale en Random Rotation.",
         lambda v: v.veranderd("density", "schaal", "draaiing", "toeval", "seed"),
         blender="Density = punten per vierkante meter. Random Value geeft elk object een eigen draaiing en grootte.",
         markeer={"density", "schaal", "draaiing"}, tab='MODIFIER'),
    Stap("Laat een golf door je naam gaan: zet Wave hoger en speel af.",
         lambda v: v.veranderd("golf") and v.afgespeeld(30),
         blender="de golf is een sinus van de tijd (Scene Time) en de plek: geen enkele keyframe nodig.",
         markeer={"golf", "play"}, tab='MODIFIER'),
    Stap("Mooi zo! Druk rechtsboven op Render. Blender maakt een filmpje waarin je naam opgroeit.",
         lambda v: v.gerenderd,
         blender="Eevee rendert alle objecten in een paar tellen per frame, ook als het er tienduizend zijn.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Gegroeid! Je filmpje staat in de map Comic Con. Kies bovenin een volgende scène."


# --- panels --------------------------------------------------------------------------------

def _hier(context):
    return context.scene.get("cc_id") == ID


def _markeer(context):
    from ..kern import gemarkeerd
    return gemarkeerd(context)


def _prop(layout, g, naam, markeer, **kw):
    rij = layout.row()
    rij.alert = naam in markeer
    rij.prop(g, naam, **kw)
    return rij


def _uitleg(layout, tekst):
    kol = layout.column(align=True)
    kol.scale_y = 0.75
    kol.enabled = False
    for regel in tekst:
        kol.label(text=regel)


class _Panel:
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'

    @classmethod
    def poll(cls, context):
        return _hier(context)


class COMICCON_PT_groeien_gn(_Panel, bpy.types.Panel):
    bl_context = "modifier"
    bl_label = "GeometryNodes"

    def draw_header(self, context):
        self.layout.label(text="", icon='GEOMETRY_NODES')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _uitleg(layout, ["Distribute Points on Faces ▸ Instance on Points"])
        kol = layout.column()
        kol.alert = "soort" in m
        kol.label(text="Object")
        kol.scale_y = 1.2
        kol.prop(g, "soort", expand=True)
        layout.separator()
        _prop(layout, g, "density", m, slider=True)
        _prop(layout, g, "schaal", m, slider=True)
        _prop(layout, g, "draaiing", m, slider=True)
        _prop(layout, g, "toeval", m, slider=True)
        _prop(layout, g, "golf", m, slider=True)
        _prop(layout, g, "seed", m)
        mod = g.naam_obj.modifiers.get("GeometryNodes") if g.naam_obj else None
        if mod is not None:
            try:
                dg = context.evaluated_depsgraph_get()
                geo = g.naam_obj.evaluated_get(dg).evaluated_geometry()
                punten = geo.instances_pointcloud()
                if punten is not None:
                    _uitleg(layout, [f"Nu {len(punten.points)} objecten."])
            except Exception:   # alleen een telling; nooit het panel laten vallen
                pass


PANELS = (COMICCON_PT_groeien_gn,)
PROPS = (("cc_groeien", CC_Groeien),)
