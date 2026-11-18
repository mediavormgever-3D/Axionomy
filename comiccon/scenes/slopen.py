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
DOEL_CELLEN = 480   # vakjes in het silhouet; twee lagen diep, dus ± 960 blokken
LAGEN = 2


def instellingen(sc):
    return sc.cc_slopen


def pin_object(sc):
    return instellingen(sc).kogel_obj


# --- wapens --------------------------------------------------------------------------------
# straal (m), Mass (kg), snelheid (m/s), richting, waar hij de naam raakt (fractie van breedte/hoogte)

WAPENS = {
    "SLOOPKOGEL": dict(straal=0.42, mass=150.0, snelheid=9.0, richting=(1.0, 0.32, -0.04), raak=(0.0, 0.42)),
    "KANONSKOGEL": dict(straal=0.2, mass=30.0, snelheid=30.0, richting=(0.1, 1.0, 0.03), raak=(0.5, 0.5)),
    "METEORIET": dict(straal=0.36, mass=90.0, snelheid=20.0, richting=(-0.32, 0.42, -1.0), raak=(0.55, 1.0)),
    "BOWLINGBAL": dict(straal=0.24, mass=45.0, snelheid=15.0, richting=(0.22, 1.0, 0.0), raak=(0.35, 0.0)),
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
    self["mass"] = w["mass"]          # zonder update: _bij_kogel komt hieronder één keer
    self["snelheid"] = w["snelheid"]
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
    zet_schokgolf(sc)
    _reset(sc)


def _bij_planeet(self, context):
    sc = self.id_data
    sc.use_gravity = True
    sc.gravity = (0.0, 0.0, -PLANETEN[self.planeet])
    _reset(sc)


def _bij_slowmo(self, context):
    sc = self.id_data
    zet_slowmo(sc)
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
    mass: bpy.props.FloatProperty(
        name="Mass", description="Hoe zwaar de kogel is, in kilo. Elk blok weegt 1 kilo",
        default=WAPENS["SLOOPKOGEL"]["mass"], min=1.0, max=1000.0, soft_max=500.0, step=100, precision=0,
        unit='MASS', update=_bij_kogel)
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
        mat, b = materialen.principled("Kogel", **{"Base Color": (0.16, 0.11, 0.08, 1), "Roughness": 0.85})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        vor = n.new('ShaderNodeTexVoronoi')
        vor.feature = 'DISTANCE_TO_EDGE'
        zet(vor, Scale=4.5, Randomness=0.9)
        kaart = n.new('ShaderNodeMapRange')
        zet(kaart, **{"From Min": 0.0, "From Max": 0.045, "To Min": 1.0, "To Max": 0.0})
        l.new(vor.outputs["Distance"], kaart.inputs["Value"])
        zet(b, **{"Emission Color": (1.0, 0.32, 0.04, 1)})
        sterk = n.new('ShaderNodeMapRange')
        zet(sterk, **{"To Min": 0.6, "To Max": 40.0})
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
    xs = [v.co.x for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    bpy.data.objects.remove(vorm)
    bpy.data.meshes.remove(me)

    def raster(b):
        uit = []
        nx, nz = int((x1 - x0) / b) + 1, int((z1 - z0) / b) + 1
        for i in range(nx):
            for k in range(nz):
                x, z = x0 + (i + 0.5) * b, z0 + (k + 0.5) * b
                if boom.ray_cast(Vector((x, -5.0, z)), Vector((0, 1, 0)), 10.0)[0] is not None:
                    uit.append((i, k))
        return uit

    b = (z1 - z0) / 12
    for _ in range(4):
        cellen = raster(b)
        if abs(len(cellen) - DOEL_CELLEN) < DOEL_CELLEN * 0.12:
            break
        b *= math.sqrt(max(len(cellen), 1) / DOEL_CELLEN)
    return _op_de_vloer(cellen), b, (x0, x1, z0, z1)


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
            obj.location = (g.links + (i - i0 + 0.5) * b, laag * b, (k - k0 + 0.5) * b)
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
    zet_schokgolf(sc)

    # Decor: vloer en achterwand botsen mee (Passive).
    decor = basis.decor(sc, "Studio", wand=3.6)
    decor_mat, _ = materialen.principled("Studio", **{"Base Color": (0.025, 0.03, 0.05, 1), "Roughness": 0.35})
    decor.data.materials.append(decor_mat)
    vloer = _doos(sc, "Vloer", (0, 0, -0.5), (40, 30, 1.0))   # dik, zodat snelle blokken er niet door schieten
    vloer.hide_render = True
    with bpy.context.temp_override(scene=sc, view_layer=vl, selected_objects=[decor, vloer], active_object=decor,
                                   object=decor):
        bpy.ops.rigidbody.objects_add(type='PASSIVE')
    decor.rigid_body.collision_shape = 'MESH'
    vloer.rigid_body.collision_shape = 'BOX'
    for obj in (decor, vloer):
        obj.rigid_body.friction = 0.8
        obj.rigid_body.restitution = 0.1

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
    midden = basis.doel(sc, "Kijkpunt", (0.2, 0.5, 0.55))
    cam = basis.camera(sc, "Camera", (-1.5, -6.0, 0.95), midden, lens=30)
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
    gloed.shadow_soft_size = 0.3
    gloed.use_shadow = False   # de lamp zit ín de meteoriet
    gloed_obj = bpy.data.objects.new("Gloed van de meteoriet", gloed)
    sc.collection.objects.link(gloed_obj)
    gloed_obj.parent = kogel

    _bij_materiaal(g, None)
    zet_slowmo(sc)
    _bij_wapen(g, None)      # zet Mass, snelheid en de baan van de kogel
    return sc


def _schokgolf(sc):
    """Een Force Field dat alleen bij de klap aanstaat (keyframes op Strength).

    Een kracht maakt elk Rigid Body wakker. Zo vallen ook puntjes en een streepje die nergens op
    rusten, en het geeft een explosie zo groot als de bezoeker wil. Keyframes op Animated van de
    blokken zelf kan niet: dan zakt de naam al vóór de klap in (gemeten).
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
    instellingen(sc).veld_obj = veld
    return veld


def zet_schokgolf(sc):
    g = instellingen(sc)
    veld = g.veld_obj
    if veld is None:
        return
    basis.wis_animatie(veld)
    f = veld.field
    # Een heel klein beetje kracht maakt alles wakker, ook bij Explosie 0.
    for frame, waarde in ((RAAK - 1, 0.0), (RAAK, max(g.explosie, 0.05)), (RAAK + 2, max(g.explosie, 0.05)),
                          (RAAK + 3, 0.0)):
        f.strength = waarde
        f.keyframe_insert("strength", frame=frame)
    for fc in basis._fcurves(veld):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT'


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


def zet_kogel(sc):
    """Vorm, Mass en baan van de kogel. De baan is zo gekozen dat hij altijd op frame RAAK de naam raakt."""
    g = instellingen(sc)
    kogel = g.kogel_obj
    w = WAPENS[g.wapen]
    oud = kogel.data
    if oud.get("wapen") != g.wapen:
        kogel.data = _kogel_mesh(g.wapen)
        if oud.users == 0:
            bpy.data.meshes.remove(oud)
    rb = kogel.rigid_body
    rb.mass = g.mass
    rb.restitution = g.bounce
    for kind in kogel.children:
        if kind.type == 'LIGHT':
            kind.data.energy = 900.0 if g.wapen == "METEORIET" else 0.0

    r = w["straal"]
    d = Vector(w["richting"]).normalized()
    fx, fz = w["raak"]
    raak = Vector((g.links + fx * g.breedte, -0.05, fz * g.hoogte))
    if g.wapen == "SLOOPKOGEL":
        raak.y = 0.15
    if g.wapen == "BOWLINGBAL":
        raak.z = r
    if g.wapen == "METEORIET":
        raak.z = g.hoogte + 0.02
    if g.veld_obj is not None:
        g.veld_obj.location = raak + d * 0.15         # de schokgolf begint net in de muur
    eind = raak - d * (r + 0.04)                     # laatste plek waar hij nog Animated is
    fps = sc.render.fps
    begin = eind - d * g.snelheid * (RAAK - 2) / fps

    basis.wis_animatie(kogel)
    kogel.rotation_euler = (0, 0, 0)
    for frame, plek in ((1, begin), (RAAK - 1, eind)):
        kogel.location = plek
        kogel.keyframe_insert("location", frame=frame)
    rb.kinematic = True
    rb.keyframe_insert("kinematic", frame=RAAK - 1)
    rb.kinematic = False
    rb.keyframe_insert("kinematic", frame=RAAK)
    for fc in basis._fcurves(kogel):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR' if fc.data_path == "location" else 'CONSTANT'
            if fc.data_path == "location":
                fc.extrapolation = 'LINEAR'
    kogel.location = begin
    rb.kinematic = True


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
    Stap("Je naam is nu een muur van honderden blokken. Druk onderin op ▶ (of op de spatiebalk) en kijk wat er gebeurt.",
         lambda v: v.afgespeeld(40),
         blender="elk blok is een Rigid Body: Blender rekent uit hoe het valt, botst en wegvliegt.",
         markeer={"play"}, tab='PHYSICS'),
    Stap("Kies een ander wapen: Kanonskogel, Meteoriet of Bowlingbal. Speel daarna weer af.",
         lambda v: v.veranderd("wapen") and v.afgespeeld(30),
         blender="de kogel is een Rigid Body met keyframes. Vlak voor de klap zet Blender Animated uit: dan vliegt hij vanzelf door.",
         markeer={"wapen"}, tab='PHYSICS'),
    Stap("Maak het erger: zet Mass of Snelheid hoger, of maak de blokken stuiterig met Bounciness. Speel weer af.",
         lambda v: v.veranderd("mass", "snelheid", "bounce", "friction") and v.afgespeeld(30),
         blender="Physics-tab ▸ Rigid Body ▸ Settings (Mass) en Surface Response (Friction, Bounciness).",
         markeer={"mass", "snelheid", "bounce"}, tab='PHYSICS'),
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
        _prop(layout, g, "mass", m, slider=True)
        _prop(layout, g, "snelheid", m, slider=True)
        _uitleg(layout, ["Mass in kilo. Een blok weegt 1 kilo.", "Snelheid in meter per seconde."])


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
          COMICCON_PT_slopen_surface, COMICCON_PT_slopen_gravity, COMICCON_PT_slopen_world,
          COMICCON_PT_slopen_materiaal)
PROPS = (("cc_slopen", CC_Slopen),)
