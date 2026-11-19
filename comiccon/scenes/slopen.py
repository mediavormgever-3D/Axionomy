# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 2, Slopen: je naam als muur van honderden blokken, en een kogel die erdoorheen gaat.

Elk blok is een echt Rigid Body (Bullet). De blokken staan op Start Deactivated: ze blijven
stil staan tot iets ze raakt, dan wordt de hele letter wakker. Losse stukjes die nergens op
rusten (het puntje van een i, de puntjes van een ë) zijn Animated tot de klap; daarna vallen ze.

De kogel is eerst Animated (keyframes op Location, met de snelheid die de bezoeker kiest) en
vlak voor de klap niet meer: dan vliegt hij met die snelheid en zijn eigen Mass door de muur.
Bij de klap gaat de Speed van de Rigid Body World omlaag: slow motion.
"""

import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .. import materialen, naam as naammod
from ..materialen import zet
from ..stappen import Stap
from . import basis

ID = "slopen"
NUMMER = 2
TITEL = "Slopen"
UITLEG = "Rigid Body: sloop je naam"
EIND = 120          # 5 seconden
RAAK = 36           # het frame waarop de kogel de naam raakt
PIEK = RAAK + 14    # plaatje: de blokken vliegen
TRAAG_TOT = RAAK + 46   # daarna loopt de tijd weer gewoon, zodat alles neerkomt
VIDEO = True
PIN = "kogel"
TABS = {'SCENE', 'PHYSICS', 'MATERIAL', 'RENDER'}
EERSTE_TAB = 'PHYSICS'
WAND = 8.0          # achterwand ver weg: ruimte om de kogel door te laten vliegen
# Eén laag van ± 500 blokken: 120 frames rekenen in ± 9 s. Twee lagen (± 930) kostten 32 s, en dan
# loopt ook het eerste afspelen drie keer zo traag (gemeten op een i9-13980HX; Bullet gebruikt één kern).
DOEL_CELLEN = 520
LAGEN = 1


def instellingen(sc):
    return sc.cc_slopen


def pin_object(sc):
    return instellingen(sc).kogel_obj


# --- wapens --------------------------------------------------------------------------------
# straal (m), snelheid (m/s), richting, waar hij de naam raakt (fractie van breedte/hoogte)

WAPENS = {
    "SLOOPKOGEL": dict(straal=0.42, snelheid=9.0, richting=(1.0, 0.32, -0.04), raak=(0.0, 0.42)),
    "KANONSKOGEL": dict(straal=0.2, snelheid=30.0, richting=(0.1, 1.0, 0.03), raak=(0.5, 0.5)),
    "METEORIET": dict(straal=0.36, snelheid=20.0, richting=(-0.32, 0.42, -1.0), raak=(0.55, 1.0)),
    "BOWLINGBAL": dict(straal=0.24, snelheid=15.0, richting=(0.22, 1.0, 0.0), raak=(0.35, 0.0)),
}

WAPEN_ITEMS = [
    ("SLOOPKOGEL", "Sloopkogel", "Een zware stalen bal die van opzij door je hele naam ramt", 'MESH_UVSPHERE', 0),
    ("KANONSKOGEL", "Kanonskogel", "Klein en heel snel, recht van voren", 'FORCE_FORCE', 1),
    ("METEORIET", "Meteoriet", "Gloeiend heet, uit de lucht", 'LIGHT_SUN', 2),
    ("BOWLINGBAL", "Bowlingbal", "Rolt over de vloer tegen de onderkant", 'SHADING_RENDERED', 3),
]

PLANETEN = {"MAAN": 1.62, "MARS": 3.71, "AARDE": 9.81, "JUPITER": 24.79, "RUIMTE": 0.0}
PLANEET_ITEMS = [
    ("MAAN", "Maan", "1,62 m/s²: alles zweeft lang door", 'WORLD', 0),
    ("MARS", "Mars", "3,71 m/s²", 'WORLD_DATA', 1),
    ("AARDE", "Aarde", "9,81 m/s²: zoals hier", 'WORLD', 2),
    ("JUPITER", "Jupiter", "24,79 m/s²: alles valt als een steen", 'WORLD_DATA', 3),
    ("RUIMTE", "Ruimte", "0 m/s²: geen zwaartekracht, alles vliegt weg", 'OUTLINER_OB_LIGHTPROBE', 4),
]

MATERIAAL_ITEMS = [
    ("SPEELGOED", "Speelgoed", "Blokjes in alle kleuren", 'COLOR', 0),
    ("STEEN", "Baksteen", "Rode stenen, zoals een echte muur", 'MOD_BUILD', 1),
    ("IJS", "IJs", "Doorzichtig blauw ijs", 'FREEZE', 2),
    ("GOUD", "Goud", "Goudstaven", 'SOLO_ON', 3),
    ("GLAS", "Glas", "Gekleurd glas", 'NODE_MATERIAL', 4),
]


# --- eigenschappen -------------------------------------------------------------------------

def _blokken(sc):
    col = bpy.data.collections.get(instellingen(sc).blokken_col) if instellingen(sc).blokken_col else None
    return list(col.objects) if col else []


def _reset(sc):
    """Rigid Body World opnieuw laten rekenen, en terug naar frame 1."""
    rbw = sc.rigidbody_world
    if rbw is not None:
        rbw.solver_iterations = rbw.solver_iterations  # elke schrijfactie zet de cache terug
    if sc.frame_current != sc.frame_start:
        sc.frame_current = sc.frame_start

    def doe():
        try:
            if sc.frame_current != sc.frame_start and not bpy.context.screen.is_animation_playing:
                sc.frame_current = sc.frame_start
        except (ReferenceError, AttributeError):
            pass
        return None
    bpy.app.timers.register(doe, first_interval=0.1)


def _bij_wapen(self, context):
    w = WAPENS[self.wapen]
    self["snelheid"] = w["snelheid"]  # zonder update: _bij_kogel komt hieronder één keer
    self["grootte"] = 1.0
    _bij_kogel(self, context)


def _bij_kogel(self, context):
    sc = self.id_data
    if self.kogel_obj is not None:
        zet_kogel(sc)
        _reset(sc)


def _bij_blokken(self, context):
    sc = self.id_data
    for b in _blokken(sc):
        rb = b.rigid_body
        if rb is not None:
            rb.friction = self.friction
            rb.restitution = self.bounce
    k = self.kogel_obj
    if k is not None and k.rigid_body is not None:
        k.rigid_body.restitution = self.bounce
    _reset(sc)


def _bij_explosie(self, context):
    sc = self.id_data
    zet_kogel(sc)
    _reset(sc)


def _bij_planeet(self, context):
    sc = self.id_data
    sc.use_gravity = True
    sc.gravity = (0.0, 0.0, -PLANETEN[self.planeet])
    _reset(sc)


def _bij_slowmo(self, context):
    sc = self.id_data
    zet_slowmo(sc)
    zet_kogel(sc)     # de kogel gaat net zo langzaam als de rest
    _reset(sc)


def _bij_materiaal(self, context):
    sc = self.id_data
    mat = blok_materiaal(self.materiaal)
    for me in {b.data for b in _blokken(sc)}:
        me.materials.clear()
        me.materials.append(mat)


class CC_Slopen(bpy.types.PropertyGroup):
    kogel_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    veld_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    blokken_col: bpy.props.StringProperty(options={'HIDDEN'})
    aantal: bpy.props.IntProperty(options={'HIDDEN'})
    zwevend: bpy.props.IntProperty(options={'HIDDEN'})
    breedte: bpy.props.FloatProperty(options={'HIDDEN'})
    hoogte: bpy.props.FloatProperty(options={'HIDDEN'})
    links: bpy.props.FloatProperty(options={'HIDDEN'})
    wapen: bpy.props.EnumProperty(name="Wapen", items=WAPEN_ITEMS, default="SLOOPKOGEL", update=_bij_wapen)
    grootte: bpy.props.FloatProperty(
        name="Scale", description="Hoe groot de kogel is. 1 = gewoon, 2 = twee keer zo groot",
        default=1.0, min=0.4, max=3.0, step=10, precision=2, update=_bij_kogel)
    snelheid: bpy.props.FloatProperty(
        name="Snelheid", description="Hoe hard de kogel aankomt, in meter per seconde",
        default=WAPENS["SLOOPKOGEL"]["snelheid"], min=1.0, max=60.0, step=50, precision=1, unit='VELOCITY',
        update=_bij_kogel)
    bounce: bpy.props.FloatProperty(
        name="Bounciness", description="Hoe hard blokken terugstuiteren. 0 = als klei, 1 = als een stuiterbal",
        default=0.15, min=0.0, max=1.0, step=5, precision=2, update=_bij_blokken)
    friction: bpy.props.FloatProperty(
        name="Friction", description="Wrijving. Laag = glad als ijs, hoog = stroef",
        default=0.6, min=0.0, max=1.0, step=5, precision=2, update=_bij_blokken)
    explosie: bpy.props.FloatProperty(
        name="Strength", description="Hoe hard de schokgolf bij de klap duwt. 0 = alleen de kogel",
        default=0.0, min=0.0, max=400.0, soft_max=200.0, step=200, precision=0, update=_bij_explosie)
    planeet: bpy.props.EnumProperty(name="Planeet", items=PLANEET_ITEMS, default="AARDE", update=_bij_planeet)
    slowmo: bpy.props.FloatProperty(
        name="Speed", description="Hoe snel de tijd loopt na de klap. 1 = gewoon, 0,25 = vier keer zo langzaam",
        default=0.3, min=0.1, max=1.0, step=5, precision=2, update=_bij_slowmo)
    materiaal: bpy.props.EnumProperty(name="Materiaal", items=MATERIAAL_ITEMS, default="SPEELGOED",
                                      update=_bij_materiaal)


# --- materialen ----------------------------------------------------------------------------

STEEN_KLEUREN = [(0.42, 0.09, 0.05), (0.55, 0.16, 0.07), (0.33, 0.07, 0.04), (0.62, 0.24, 0.12), (0.47, 0.12, 0.08)]
GLAS_KLEUREN = [(1.0, 0.2, 0.35), (1.0, 0.75, 0.1), (0.15, 0.7, 1.0), (0.3, 1.0, 0.45), (0.7, 0.3, 1.0)]


def _random(mat):
    n = mat.node_tree.nodes
    info = n.new('ShaderNodeObjectInfo')
    info.location = (-700, 0)
    return info.outputs["Random"]


def blok_materiaal(soort):
    if soort == "SPEELGOED":
        mat, b = materialen.principled("Blok", **{"Roughness": 0.3, "Coat Weight": 0.6, "Coat Roughness": 0.08})
        r = materialen.ramp(mat.node_tree.nodes, materialen.CONFETTI_KLEUREN[:6])
        mat.node_tree.links.new(_random(mat), r.inputs["Fac"])
        mat.node_tree.links.new(r.outputs["Color"], b.inputs["Base Color"])
    elif soort == "STEEN":
        mat, b = materialen.principled("Blok", **{"Roughness": 0.85})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        r = materialen.ramp(n, STEEN_KLEUREN)
        l.new(_random(mat), r.inputs["Fac"])
        ruis = n.new('ShaderNodeTexNoise')
        zet(ruis, Scale=45.0, Detail=6.0)
        mix = n.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        zet(mix, Factor=0.35)
        l.new(r.outputs["Color"], mix.inputs[6])
        l.new(ruis.outputs["Color"], mix.inputs[7])
        l.new(mix.outputs[2], b.inputs["Base Color"])
        bump = n.new('ShaderNodeBump')
        zet(bump, Strength=0.25)
        l.new(ruis.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    elif soort == "IJS":
        mat, b = materialen.principled("Blok", **{"Base Color": (0.75, 0.92, 1.0, 1), "Roughness": 0.06, "IOR": 1.31,
                                                  "Transmission Weight": 1.0})
        mat.use_raytrace_refraction = True
        mat.surface_render_method = 'DITHERED'
    elif soort == "GOUD":
        mat, b = materialen.principled("Blok", **{"Base Color": (1.0, 0.66, 0.2, 1), "Metallic": 1.0})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        kaart = n.new('ShaderNodeMapRange')
        zet(kaart, **{"To Min": 0.08, "To Max": 0.32})
        l.new(_random(mat), kaart.inputs["Value"])
        l.new(kaart.outputs["Result"], b.inputs["Roughness"])
    else:  # GLAS
        mat, b = materialen.principled("Blok", **{"Roughness": 0.03, "IOR": 1.45, "Transmission Weight": 1.0})
        r = materialen.ramp(mat.node_tree.nodes, GLAS_KLEUREN)
        mat.node_tree.links.new(_random(mat), r.inputs["Fac"])
        mat.node_tree.links.new(r.outputs["Color"], b.inputs["Base Color"])
        mat.use_raytrace_refraction = True
        mat.surface_render_method = 'DITHERED'
    return mat


def kogel_materiaal(wapen):
    if wapen == "METEORIET":
        # Donkere korst met gloeiende scheuren: Voronoi (Distance to Edge) bepaalt waar het gloeit.
        mat, b = materialen.principled("Kogel", **{"Base Color": (0.02, 0.016, 0.014, 1), "Roughness": 0.9})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        vor = n.new('ShaderNodeTexVoronoi')
        vor.feature = 'DISTANCE_TO_EDGE'
        zet(vor, Scale=4.5, Randomness=0.9)
        kaart = n.new('ShaderNodeMapRange')
        zet(kaart, **{"From Min": 0.0, "From Max": 0.025, "To Min": 1.0, "To Max": 0.0})
        l.new(vor.outputs["Distance"], kaart.inputs["Value"])
        zet(b, **{"Emission Color": (1.0, 0.32, 0.04, 1)})
        sterk = n.new('ShaderNodeMapRange')
        zet(sterk, **{"To Min": 0.0, "To Max": 60.0})
        l.new(kaart.outputs["Result"], sterk.inputs["Value"])
        l.new(sterk.outputs["Result"], b.inputs["Emission Strength"])
        bump = n.new('ShaderNodeBump')
        zet(bump, Strength=0.6)
        l.new(kaart.outputs["Result"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    elif wapen == "BOWLINGBAL":
        mat, b = materialen.principled("Kogel", **{"Roughness": 0.08, "Coat Weight": 1.0, "Coat Roughness": 0.02})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        golf = n.new('ShaderNodeTexWave')
        zet(golf, Scale=1.2, Distortion=9.0, Detail=4.0)
        r = materialen.ramp(n, [(0.02, 0.05, 0.5), (0.4, 0.05, 0.6), (0.05, 0.3, 0.9)], interpolatie='LINEAR')
        l.new(golf.outputs["Fac"], r.inputs["Fac"])
        l.new(r.outputs["Color"], b.inputs["Base Color"])
    elif wapen == "KANONSKOGEL":
        mat, b = materialen.principled("Kogel", **{"Base Color": (0.03, 0.03, 0.035, 1), "Metallic": 1.0,
                                                   "Roughness": 0.35})
    else:
        mat, b = materialen.principled("Kogel", **{"Base Color": (0.25, 0.26, 0.28, 1), "Metallic": 1.0,
                                                   "Roughness": 0.22})
    return mat


# --- bouwen --------------------------------------------------------------------------------

def hoofdletters(naam):
    """In hoofdletters, zoals op een muur. Zonder staarten onder de regel (g, j, p, y) staat elke
    letter op de vloer. Een teken zonder hoofdletter in het font blijft zoals het was."""
    return "".join(c.upper() if len(c.upper()) == 1 and c.upper() in naammod.TEKENS else c for c in naam)


def _cellen(sc, naam):
    """Vakjes (x, z) in het silhouet van de naam. Gemeten met stralen van voren door de letters."""
    vorm = naammod.naam_mesh(sc, hoofdletters(naam), naam + " (vorm)", "TitanOne-Regular.ttf", breedte=4.6,
                             hoogte=1.55, extrude=0.1, spatiering=1.15)
    me = vorm.data
    boom = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    deel = {}   # vlak → welk los deel van de tekst (een letter, een puntje)
    for nr, vlakken in enumerate(naammod._eilanden(me)):
        for f in vlakken:
            deel[f] = nr
    xs = [v.co.x for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    bpy.data.objects.remove(vorm)
    bpy.data.meshes.remove(me)

    def raster(b):
        uit = {}
        nx, nz = int((x1 - x0) / b) + 1, int((z1 - z0) / b) + 1
        for i in range(nx):
            for k in range(nz):
                x, z = x0 + (i + 0.5) * b, z0 + (k + 0.5) * b
                raak = boom.ray_cast(Vector((x, -5.0, z)), Vector((0, 1, 0)), 10.0)
                if raak[0] is not None:
                    uit[(i, k)] = deel.get(raak[2], 0)
        return uit

    b = (z1 - z0) / 12
    for _ in range(4):
        cellen = raster(b)
        if abs(len(cellen) - DOEL_CELLEN) < DOEL_CELLEN * 0.12:
            break
        b *= math.sqrt(max(len(cellen), 1) / DOEL_CELLEN)
    return _op_de_vloer(_los_van_elkaar(cellen)), b, (x0, x1, z0, z1)


def _los_van_elkaar(cellen):
    """Tussen twee letters altijd een vakje ruimte, ook schuin.

    Letters die elkaar raken (al is het met een hoekje) zijn voor Bullet één 'simulation island':
    raakt de kogel er één, dan wordt de hele naam wakker en zakken W, M en A (trapjes blokken) ook
    ver van de klap in (gemeten: 144 van de 306 blokken op meer dan 1,6 m, al één frame na de klap).
    """
    weg = set()
    for (i, k), a in cellen.items():
        for di in (-1, 0, 1):
            for dk in (-1, 0, 1):
                b = cellen.get((i + di, k + dk))
                if b is not None and b != a and a > b:
                    weg.add((i, k))
    return [c for c in cellen if c not in weg]


def _eilanden(cellen):
    alle, gezien, uit = set(cellen), set(), []
    for c in cellen:
        if c in gezien:
            continue
        groep, rij = [], [c]
        gezien.add(c)
        while rij:
            i, k = rij.pop()
            groep.append((i, k))
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (i + d[0], k + d[1])
                if n in alle and n not in gezien:
                    gezien.add(n)
                    rij.append(n)
        uit.append(groep)
    return uit


def _op_de_vloer(cellen):
    """Elke letter met zijn onderkant op de vloer. Een J of Q steekt onder de regel; anders zouden
    alle andere letters zweven. Puntjes, accenten en een streepje schuiven mee met de letter eronder."""
    groepen = _eilanden(cellen)
    hoog = max(max(k for _, k in g) - min(k for _, k in g) + 1 for g in groepen)
    letters = [g for g in groepen if max(k for _, k in g) - min(k for _, k in g) + 1 >= hoog * 0.5]
    schuif = {}
    for g in letters:
        schuif[id(g)] = min(k for _, k in g)
    bodem = min(schuif.values())
    for g in groepen:
        if id(g) in schuif:
            continue
        xs = {i for i, _ in g}
        onder = [l for l in letters if xs & {i for i, _ in l} and max(k for _, k in l) < min(k for _, k in g)]
        if onder:
            schuif[id(g)] = schuif[id(max(onder, key=lambda l: len(xs & {i for i, _ in l})))]
        else:
            schuif[id(g)] = sorted(schuif[id(l)] for l in letters)[len(letters) // 2]
    uit = set()
    for g in groepen:
        s = schuif[id(g)] - bodem
        for i, k in g:
            uit.add((i, k - s))
    return sorted(uit)


def _zwevend(cellen):
    """Vakjes die niet via buren op de vloer (rij 0) rusten: puntjes, accenten."""
    alle = set(cellen)
    bodem = min(k for _, k in cellen)
    gezien = {c for c in cellen if c[1] == bodem}
    rij = list(gezien)
    while rij:
        i, k = rij.pop()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            c = (i + d[0], k + d[1])
            if c in alle and c not in gezien:
                gezien.add(c)
                rij.append(c)
    return alle - gezien


def _blok_mesh(b):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=b * 0.998)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b * 0.07, segments=1, affect='EDGES')
    me = bpy.data.meshes.new("Blok")
    bm.to_mesh(me)
    bm.free()
    return me


def bouw(naam):
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, look='AgX - Punchy')
    sc["cc_id"] = ID
    g = instellingen(sc)
    basis.wereldkleur(sc, (0.008, 0.012, 0.03), 1.0)
    sc.eevee.use_raytracing = True
    sc.use_gravity = True
    sc.gravity = (0.0, 0.0, -PLANETEN["AARDE"])

    cellen, b, (x0, x1, z0, z1) = _cellen(sc, naam)
    zweef = _zwevend(cellen)
    i0 = min(i for i, _ in cellen)
    k0 = min(k for _, k in cellen)
    breedte = (max(i for i, _ in cellen) - i0 + 1) * b
    g.breedte, g.hoogte = breedte, (max(k for _, k in cellen) - k0 + 1) * b
    g.links = -breedte / 2

    with bpy.context.temp_override(scene=sc):
        bpy.ops.rigidbody.world_add()
    rbw = sc.rigidbody_world
    rbw.substeps_per_frame = 10
    rbw.solver_iterations = 12
    rbw.point_cache.frame_start = 1
    rbw.point_cache.frame_end = EIND

    col = bpy.data.collections.new(f"Blokken {naam}")
    sc.collection.children.link(col)
    g.blokken_col = col.name
    me = _blok_mesh(b)
    blokken, zwevers = [], []
    for (i, k) in cellen:
        for laag in range(LAGEN):
            obj = bpy.data.objects.new("Blok", me)
            obj.location = (g.links + (i - i0 + 0.5) * b, laag * b, (k - k0 + 0.5) * b + 0.001)
            col.objects.link(obj)
            blokken.append(obj)
            if (i, k) in zweef:
                zwevers.append(obj)
    g.aantal = len(blokken)

    vl = sc.view_layers[0]
    with bpy.context.temp_override(scene=sc, view_layer=vl, selected_objects=blokken, active_object=blokken[0],
                                   object=blokken[0]):
        bpy.ops.rigidbody.objects_add(type='ACTIVE')
    for obj in blokken:
        rb = obj.rigid_body
        rb.collision_shape = 'BOX'
        rb.mass = 1.0
        rb.friction = g.friction
        rb.restitution = g.bounce
        rb.use_margin = True
        rb.collision_margin = 0.001
        rb.use_deactivation = True
        rb.use_start_deactivated = True   # stil tot iets ze raakt; de schokgolf maakt ze bij de klap wakker
        rb.deactivate_linear_velocity = 0.25
        rb.deactivate_angular_velocity = 0.3
    g.zwevend = len(zwevers)
    _schokgolf(sc)

    # Decor: vloer en achterwand botsen mee (Passive).
    decor = basis.decor(sc, "Studio", wand=WAND)
    decor_mat, _ = materialen.principled("Studio", **{"Base Color": (0.025, 0.03, 0.05, 1), "Roughness": 0.35})
    decor.data.materials.append(decor_mat)
    vloer = _doos(sc, "Vloer", (0, 0, -0.503), (40, 30, 1.0))   # net onder de vloer van het decor: geen flikkerband   # dik, zodat snelle blokken er niet door schieten
    vloer.hide_render = True
    with bpy.context.temp_override(scene=sc, view_layer=vl, selected_objects=[decor, vloer], active_object=decor,
                                   object=decor):
        bpy.ops.rigidbody.objects_add(type='PASSIVE')
    decor.rigid_body.collision_shape = 'MESH'
    vloer.rigid_body.collision_shape = 'BOX'
    for obj in (decor, vloer):
        obj.rigid_body.friction = 0.8
        obj.rigid_body.restitution = 0.1
        # Standaard 4 cm marge: dan zitten de onderste blokken al 'in' de vloer, en zodra ze wakker
        # worden duwt Bullet hele letters omhoog, die daarna omvallen (gemeten).
        obj.rigid_body.use_margin = True
        obj.rigid_body.collision_margin = 0.0

    # De kogel.
    kogel = bpy.data.objects.new("Kogel", _kogel_mesh("SLOOPKOGEL"))
    sc.collection.objects.link(kogel)
    with bpy.context.temp_override(scene=sc, view_layer=vl, selected_objects=[kogel], active_object=kogel,
                                   object=kogel):
        bpy.ops.rigidbody.objects_add(type='ACTIVE')
    kogel.rigid_body.collision_shape = 'SPHERE'
    kogel.rigid_body.friction = 0.5
    kogel.rigid_body.use_deactivation = False
    g.kogel_obj = kogel

    # Camera laag en dichtbij: dan lijkt de muur groot. Licht met contrast: warm van voren, koel van achter.
    midden = basis.doel(sc, "Kijkpunt", (0.15, 0.4, 0.5))
    cam = basis.camera(sc, "Camera", (-1.2, -6.2, 1.0), midden, lens=36)
    _schok(cam)
    basis.lamp(sc, "Licht 1", 'AREA', (-3.0, -3.5, 4.2), 900, (1.0, 0.9, 0.78), midden, grootte=2.5)
    basis.lamp(sc, "Licht 2", 'AREA', (3.2, 2.6, 2.6), 900, (0.35, 0.6, 1.0), midden, grootte=1.5)
    basis.lamp(sc, "Licht 3", 'AREA', (3.6, -3.8, 0.8), 160, (1.0, 0.55, 0.75), midden, grootte=3.0)
    spot = basis.lamp(sc, "Licht achtergrond", 'SPOT', (0, -0.5, 6.5), 700, (0.3, 0.45, 1.0), None, grootte=0.5)
    spot.data.spot_size = math.radians(70)
    spot.data.spot_blend = 0.9
    spot.rotation_euler = (math.radians(-25), 0, 0)
    gloed = bpy.data.lights.new("Gloed van de meteoriet", 'POINT')
    gloed.color = (1.0, 0.35, 0.06)
    gloed.shadow_soft_size = 0.02   # klein: anders steekt de lamp door de korst en is die licht
    gloed.use_shadow = False   # de lamp zit ín de meteoriet
    gloed_obj = bpy.data.objects.new("Gloed van de meteoriet", gloed)
    sc.collection.objects.link(gloed_obj)
    gloed_obj.parent = kogel

    _bij_materiaal(g, None)
    zet_slowmo(sc)
    _bij_wapen(g, None)      # zet snelheid, grootte en de baan van de kogel
    return sc


def _schokgolf(sc):
    """Een Force Field dat alleen bij de klap op de plek van de klap staat (zet_kogel).

    Keyframes op Location, niet op Strength: een keyframe op een instelling van het veld maakt de
    hele naam wakker (gemeten). Strength is de Explosie van de bezoeker.
    """
    veld = bpy.data.objects.new("Schokgolf", None)
    veld.empty_display_type = 'SPHERE'
    veld.empty_display_size = 0.3
    sc.collection.objects.link(veld)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0], object=veld, active_object=veld,
                                   selected_objects=[veld]):
        bpy.ops.object.forcefield_toggle()
    f = veld.field
    f.type = 'FORCE'
    f.shape = 'POINT'
    f.falloff_type = 'SPHERE'
    f.falloff_power = 2.0
    f.use_min_distance = True
    f.distance_min = 0.25
    # Alleen dichtbij: zonder Max Distance duwt het veld ook op 50 m nog een beetje, en dan wordt de
    # hele naam wakker en vallen W, M en A (trapjes blokken) overal om (gemeten).
    f.use_max_distance = True
    f.distance_max = 1.3
    instellingen(sc).veld_obj = veld
    return veld


def _doos(sc, naam, plek, maat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    obj = basis.mesh_object(sc, naam, bm)
    obj.location = plek
    obj.scale = maat
    return obj


def _kogel_mesh(wapen):
    w = WAPENS[wapen]
    bm = bmesh.new()
    if wapen == "METEORIET":
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=w["straal"])
        import random
        rnd = random.Random(3)
        for v in bm.verts:
            v.co *= 1.0 + rnd.uniform(-0.13, 0.1)
    else:
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=w["straal"])
    me = bpy.data.meshes.new("Kogel " + wapen.title())
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.materials.append(kogel_materiaal(wapen))
    me["wapen"] = wapen
    return me


def _speed_op(sc):
    """Speed van de Rigid Body World per frame, zoals de F-Curve hem geeft."""
    fc = next((f for f in basis._fcurves(sc) if f.data_path == "rigidbody_world.time_scale"), None)
    return (lambda frame: fc.evaluate(frame)) if fc is not None else (lambda frame: 1.0)


def zet_kogel(sc):
    """Vorm, grootte en baan van de kogel; ook de plek van de schokgolf.

    De kogel is de hele tijd Animated: keyframes op Location, elk frame één. Hij raakt de naam
    altijd op frame RAAK en gaat er onstuitbaar doorheen. Vanaf de klap gaat hij even langzaam als
    de rest (Speed van de Rigid Body World), anders vliegt hij in een slow motion op gewone snelheid.
    Animated aan en uit zetten met keyframes kan niet: dan wordt de hele naam in één klap wakker en
    zakken W, M en A overal in (gemeten).
    """
    g = instellingen(sc)
    kogel = g.kogel_obj
    w = WAPENS[g.wapen]
    oud = kogel.data
    if oud.get("wapen") != g.wapen:
        kogel.data = _kogel_mesh(g.wapen)
        if oud.users == 0:
            bpy.data.meshes.remove(oud)
    kogel.scale = (g.grootte,) * 3
    rb = kogel.rigid_body
    rb.kinematic = True
    rb.restitution = g.bounce
    for kind in kogel.children:
        if kind.type == 'LIGHT':
            kind.data.energy = 900.0 * g.grootte if g.wapen == "METEORIET" else 0.0

    r = w["straal"] * g.grootte
    d = Vector(w["richting"]).normalized()
    fx, fz = w["raak"]
    raak = Vector((g.links + fx * g.breedte, -0.05, fz * g.hoogte))
    if g.wapen == "SLOOPKOGEL":
        raak.y = 0.15
    if g.wapen == "BOWLINGBAL":
        raak.z = r
    if g.wapen == "METEORIET":
        raak.z = g.hoogte + 0.02
    contact = raak - d * (r + 0.02)          # middelpunt op het moment dat hij de naam raakt

    # Hoe ver mag hij door: tot de achterwand, of tot de vloer.
    stop = 40.0
    if d.y > 0.05:
        stop = min(stop, (WAND - 0.2 - r - contact.y) / d.y)
    if d.z < -0.05:
        stop = min(stop, (contact.z - r * 0.45) / -d.z)

    fps = sc.render.fps
    speed = _speed_op(sc)
    basis.wis_animatie(kogel)
    kogel.rotation_euler = (0, 0, 0)
    as_ = Vector((-d.y, d.x, 0)).normalized() if abs(d.z) < 0.9 else Vector((1, 0, 0))
    afstand = 0.0
    for frame in range(1, EIND + 1):
        if frame <= RAAK:
            s = -g.snelheid * (RAAK - frame) / fps
        else:
            afstand += g.snelheid * speed(frame - 0.5) / fps
            s = min(afstand, stop)
        kogel.location = contact + d * s
        kogel.keyframe_insert("location", frame=frame)
        if g.wapen == "BOWLINGBAL":   # rollen: draaien zo ver als hij rolt
            from mathutils import Quaternion
            kogel.rotation_euler = Quaternion(as_, (s + 20.0) / r).to_euler()
            kogel.keyframe_insert("rotation_euler", frame=frame)
    for fc in basis._fcurves(kogel):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'

    # Schokgolf: ver onder de vloer, alleen bij de klap op de plek van de klap (keyframes op Location).
    veld = g.veld_obj
    if veld is not None:
        basis.wis_animatie(veld)
        veld.field.strength = max(g.explosie, 0.0)
        weg = Vector((0, 0, -60))
        for frame, plek in ((RAAK - 1, weg), (RAAK, raak + d * 0.15), (RAAK + 3, weg)):
            veld.location = plek
            veld.keyframe_insert("location", frame=frame)
        for fc in basis._fcurves(veld):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'


def zet_slowmo(sc):
    """Speed van de Rigid Body World: gewoon tot vlak voor de klap, dan langzaam, en op het eind weer
    gewoon zodat alles neerkomt (keyframes)."""
    g = instellingen(sc)
    rbw = sc.rigidbody_world
    if sc.animation_data and sc.animation_data.action:
        basis.wis_animatie(sc)
    for frame, waarde in ((RAAK - 1, 1.0), (RAAK + 3, g.slowmo), (TRAAG_TOT, g.slowmo), (TRAAG_TOT + 14, 1.0)):
        rbw.time_scale = waarde
        sc.keyframe_insert("rigidbody_world.time_scale", frame=frame)


def _schok(cam):
    """Camera schudt even bij de klap: een Noise-modifier op de F-Curves, alleen rond RAAK."""
    cam.keyframe_insert("location", frame=1)
    for fc in basis._fcurves(cam):
        if fc.data_path != "location" or fc.array_index == 1:
            continue
        mod = fc.modifiers.new('NOISE')
        mod.scale = 1.5
        mod.strength = 0.09
        mod.phase = 3.0 + fc.array_index * 7
        mod.use_restricted_range = True
        mod.frame_start = RAAK
        mod.frame_end = RAAK + 16
        mod.blend_in = 1
        mod.blend_out = 12


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("Je naam is nu een muur van honderden blokken. Druk onderin op ▶ (of op de spatiebalk). De eerste keer rekent Blender alles uit, dat gaat wat langzamer.",
         lambda v: v.afgespeeld(40),
         blender="elk blok is een Rigid Body: Blender rekent uit hoe het valt, botst en wegvliegt.",
         markeer={"play"}, tab='PHYSICS'),
    Stap("Kies een ander wapen: Kanonskogel, Meteoriet of Bowlingbal. Speel daarna weer af.",
         lambda v: v.veranderd("wapen") and v.afgespeeld(30),
         blender="de kogel is een Rigid Body met Animated aan: hij volgt keyframes en niets houdt hem tegen.",
         markeer={"wapen"}, tab='PHYSICS'),
    Stap("Maak het erger: zet de Snelheid hoger, maak de kogel groter met Scale, of zet een Explosie bij de klap. Speel weer af.",
         lambda v: v.veranderd("grootte", "snelheid", "bounce", "friction", "explosie") and v.afgespeeld(30),
         blender="de explosie is een Force Field. Bounciness en Friction staan bij Surface Response.",
         markeer={"grootte", "snelheid", "explosie"}, tab='PHYSICS'),
    Stap("Sloop je naam op een andere planeet. Op de Maan zweeft alles, op Jupiter valt het als een steen. Speel af.",
         lambda v: v.veranderd("planeet", "slowmo") and v.afgespeeld(30),
         blender="Scene-tab ▸ Gravity. Bij Rigid Body World zet Speed de slow motion.",
         markeer={"planeet", "slowmo"}, tab='SCENE'),
    Stap("Waar is je naam van gemaakt? Kies Baksteen, IJs, Goud of Glas.",
         lambda v: v.veranderd("materiaal"),
         blender="elk blok is een kopie met hetzelfde materiaal; Object Info ▸ Random geeft elk blok een eigen kleur.",
         markeer={"materiaal"}, tab='MATERIAL'),
    Stap("Klaar om te slopen? Druk rechtsboven op Render. Blender maakt een filmpje van de klap, in slow motion!",
         lambda v: v.gerenderd,
         blender="eerst rekent Blender alle blokken uit (bake), dan rendert Eevee elk frame.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Gesloopt! Je filmpje staat in de map Comic Con. Kies bovenin een volgende scène."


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


class COMICCON_PT_slopen_rigidbody(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_label = "Rigid Body"

    def draw_header(self, context):
        self.layout.label(text="", icon='RIGID_BODY')

    def draw(self, context):
        g = instellingen(context.scene)
        _uitleg(self.layout, [f"Je naam: {g.aantal} blokken, elk een Rigid Body.",
                              "De kogel is er ook een. Kies hem hieronder."])


class COMICCON_PT_slopen_wapen(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_slopen_rigidbody"
    bl_label = "Wapen"

    def draw(self, context):
        g, m = instellingen(context.scene), _markeer(context)
        kol = self.layout.column()
        kol.alert = "wapen" in m
        kol.scale_y = 1.3
        kol.prop(g, "wapen", expand=True)


class COMICCON_PT_slopen_settings(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_slopen_rigidbody"
    bl_label = "Settings"

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        rij = layout.row()
        rij.enabled = False
        if g.kogel_obj is not None and g.kogel_obj.rigid_body is not None:
            rij.prop(g.kogel_obj.rigid_body, "kinematic", text="Animated")
        _prop(layout, g, "snelheid", m, slider=True)
        _prop(layout, g, "grootte", m, slider=True)
        _uitleg(layout, ["Animated: de kogel volgt keyframes.", "Snelheid in meter per seconde."])


class COMICCON_PT_slopen_veld(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_label = "Force Field"

    def draw_header(self, context):
        self.layout.label(text="", icon='FORCE_FORCE')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "explosie", m, slider=True)
        _uitleg(layout, ["Een explosie op de plek van de klap.", "0 = alleen de kogel."])


class COMICCON_PT_slopen_surface(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_slopen_rigidbody"
    bl_label = "Surface Response"

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "friction", m, slider=True)
        _prop(layout, g, "bounce", m, slider=True)
        _uitleg(layout, ["Voor alle blokken en de kogel."])


class COMICCON_PT_slopen_gravity(_Panel, bpy.types.Panel):
    bl_context = "scene"
    bl_label = "Gravity"

    def draw_header(self, context):
        self.layout.label(text="", icon='FORCE_FORCE')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "planeet" in m
        kol.scale_y = 1.2
        kol.prop(g, "planeet", expand=True)
        rij = layout.row()
        rij.enabled = False
        rij.label(text=f"Gravity Z: {context.scene.gravity[2]:.2f} m/s²")


class COMICCON_PT_slopen_world(_Panel, bpy.types.Panel):
    bl_context = "scene"
    bl_label = "Rigid Body World"

    def draw_header(self, context):
        self.layout.label(text="", icon='PHYSICS')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "slowmo", m, slider=True)
        _uitleg(layout, ["Speed na de klap. 1 = gewoon,", "lager = slow motion."])


class COMICCON_PT_slopen_materiaal(_Panel, bpy.types.Panel):
    bl_context = "material"
    bl_label = "Material"

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "materiaal" in m
        kol.scale_y = 1.3
        kol.prop(g, "materiaal", expand=True)
        _uitleg(layout, ["Eén materiaal voor alle blokken.", "Toch heeft elk blok een eigen kleur."])


PANELS = (COMICCON_PT_slopen_rigidbody, COMICCON_PT_slopen_wapen, COMICCON_PT_slopen_settings,
          COMICCON_PT_slopen_surface, COMICCON_PT_slopen_veld, COMICCON_PT_slopen_gravity, COMICCON_PT_slopen_world,
          COMICCON_PT_slopen_materiaal)
PROPS = (("cc_slopen", CC_Slopen),)
