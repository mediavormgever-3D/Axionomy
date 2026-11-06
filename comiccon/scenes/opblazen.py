# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 1, Opblazen: je naam als ballon. Echte Cloth-physics met Pressure, en confetti op het hoogtepunt.

De naam is een gesloten mesh (Voxel Remesh) met de Cloth-modifier en Pressure: lucht in een stoffen
zak. Pressure loopt in de animatie op van 0 naar de waarde van de bezoeker (keyframes), zodat je
het opblazen ziet als de tijdlijn loopt. Op het hoogtepunt (frame PIEK) spuit een particle system
achter de naam confetti weg.
"""

import math

import bpy
from mathutils import Vector

from .. import materialen, naam as naammod
from ..materialen import zet
from ..stappen import Stap
from . import basis

ID = "opblazen"
NUMMER = 1
TITEL = "Opblazen"
UITLEG = "Physics: je naam als ballon"
EIND = 96           # 4 seconden
PIEK = 34           # hier is de naam het dikst; dan komt de confetti
VIDEO = True
PIN = "naam"
TABS = {'PHYSICS', 'MATERIAL', 'RENDER'}
NAAM_Z = 1.3

# Wat een bezoeker het eerst ziet: duidelijk opgeblazen, zonder zwaartekracht.
STANDAARD = dict(pressure=5.0, gravity=0.0, mass=0.3, tension=6.0, air=1.0)


def instellingen(sc):
    return sc.cc_opblazen


# --- eigenschappen (wat de panels tonen) ---------------------------------------------------

def _naam(sc):
    return instellingen(sc).naam_obj


def _cloth(sc):
    obj = _naam(sc)
    return obj.modifiers.get("Cloth") if obj else None


def _terug_naar_begin(sc):
    """Na een wijziging opnieuw beginnen bij frame 1: Cloth rekent vanaf het begin opnieuw.

    Meteen, en voor de zekerheid nog een keer in de volgende ronde: een animatie die net stopte,
    kan het frame nog één keer verzetten.
    """
    if sc.frame_current != sc.frame_start:
        sc.frame_current = sc.frame_start

    def doe():
        try:
            if sc.frame_current != sc.frame_start and not bpy.context.screen.is_animation_playing:
                sc.frame_current = sc.frame_start
        except (ReferenceError, AttributeError):  # scene is net weggegooid (volgende bezoeker)
            pass
        return None
    bpy.app.timers.register(doe, first_interval=0.1)


def zet_druk(sc):
    """Keyframes op Pressure: 0 → waarde bij het hoogtepunt, eventueel leeglopen op het eind."""
    g, obj, mod = instellingen(sc), _naam(sc), _cloth(sc)
    if mod is None:
        return
    s = mod.settings
    basis.wis_animatie(obj)
    p = g.pressure * g.druk_schaal   # kleine letters (lange naam) hebben meer druk nodig voor hetzelfde effect
    leeg = -abs(p) - 4 * g.druk_schaal
    punten = [(1, 0.0), (PIEK - 6, p), (EIND, p)]
    if g.leeglopen:
        punten = [(1, 0.0), (PIEK - 6, p), (58, p), (70, leeg), (EIND, leeg)]
    basis.keyframes(s, "uniform_pressure_force", punten)
    s.uniform_pressure_force = p
    mod.point_cache.frame_end = EIND


def _bij_physics(self, context):
    sc = self.id_data
    mod = _cloth(sc)
    if mod is None:
        return
    s = mod.settings
    s.effector_weights.gravity = self.gravity
    s.mass = self.mass
    for naam in ("tension_stiffness", "compression_stiffness", "shear_stiffness"):
        setattr(s, naam, self.tension)
    s.air_damping = self.air
    zet_druk(sc)
    s.quality = s.quality  # elke schrijfactie op Cloth zet de cache terug; keyframes alleen doen dat niet
    _terug_naar_begin(sc)


def _bij_materiaal(self, context):
    obj = _naam(self.id_data)
    if obj is not None:
        mat = maak_materiaal(self.materiaal, self.kleur)
        obj.data.materials.clear()
        obj.data.materials.append(mat)


MATERIALEN = [
    ("BALLON", "Ballon", "Glanzend rubber, zoals een echte ballon", 'MATSPHERE', 0),
    ("CHROOM", "Chroom", "Spiegelend metaal", 'NODE_MATERIAL', 1),
    ("GOUD", "Goud", "Geel, glanzend metaal", 'SOLO_ON', 2),
    ("SNOEP", "Snoep", "Strepen, zoals een zuurstok", 'SEQUENCE_COLOR_01', 3),
    ("GELEI", "Gelei", "Doorzichtig en zacht, zoals een gummibeer", 'OUTLINER_DATA_META', 4),
    ("GLITTER", "Glitter", "Fonkelt in het licht", 'LIGHT_SUN', 5),
]
MET_KLEUR = {"BALLON", "SNOEP", "GELEI", "GLITTER"}


class CC_Opblazen(bpy.types.PropertyGroup):
    naam_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    pressure: bpy.props.FloatProperty(
        name="Pressure", description="Hoeveel lucht erin gaat. Hoger = dikker. Onder nul = leeglopen",
        default=STANDAARD["pressure"], min=-15.0, max=20.0, step=50, precision=1, update=_bij_physics)
    leeglopen: bpy.props.BoolProperty(
        name="Lek prikken op het eind", description="Na het hoogtepunt loopt de lucht eruit",
        default=False, update=_bij_physics)
    gravity: bpy.props.FloatProperty(
        name="Gravity", description="Zwaartekracht. 1 = zoals op aarde, 0 = gewichtloos, zoals in de ruimte",
        default=STANDAARD["gravity"], min=0.0, max=2.0, step=10, precision=2, update=_bij_physics)
    mass: bpy.props.FloatProperty(
        name="Vertex Mass", description="Hoe zwaar elk puntje van de ballon is. Zwaar = langzamer opblazen",
        default=STANDAARD["mass"], min=0.05, max=3.0, step=5, precision=2, update=_bij_physics)
    tension: bpy.props.FloatProperty(
        name="Tension", description="Hoe stug het rubber is. Laag = slap en wiebelig, hoog = stijf",
        default=STANDAARD["tension"], min=0.5, max=40.0, step=50, precision=1, update=_bij_physics)
    air: bpy.props.FloatProperty(
        name="Air Viscosity", description="Luchtweerstand. Hoog = alsof hij door stroop beweegt",
        default=STANDAARD["air"], min=0.0, max=10.0, step=20, precision=1, update=_bij_physics)
    druk_schaal: bpy.props.FloatProperty(default=1.0, options={'HIDDEN'})
    materiaal: bpy.props.EnumProperty(name="Materiaal", items=MATERIALEN, default="BALLON", update=_bij_materiaal)
    kleur: bpy.props.FloatVectorProperty(name="Kleur", subtype='COLOR', size=3, min=0, max=1,
                                         default=(0.95, 0.08, 0.18), update=_bij_materiaal)


# --- materialen ----------------------------------------------------------------------------

def maak_materiaal(soort, kleur):
    k = materialen.kleur4(kleur)
    if soort == "BALLON":
        mat, b = materialen.principled("Ballon", **{"Base Color": k, "Roughness": 0.22, "Coat Weight": 1.0,
                                                    "Coat Roughness": 0.04, "Specular IOR Level": 0.6})
    elif soort == "CHROOM":
        mat, b = materialen.principled("Chroom", **{"Base Color": (0.92, 0.93, 0.95, 1), "Metallic": 1.0, "Roughness": 0.04})
    elif soort == "GOUD":
        mat, b = materialen.principled("Goud", **{"Base Color": (1.0, 0.68, 0.22, 1), "Metallic": 1.0, "Roughness": 0.14})
    elif soort == "SNOEP":
        mat, b = materialen.principled("Snoep", **{"Roughness": 0.25, "Coat Weight": 1.0, "Coat Roughness": 0.05})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        coord = n.new('ShaderNodeTexCoord')
        golf = n.new('ShaderNodeTexWave')
        golf.wave_type = 'BANDS'
        golf.bands_direction = 'DIAGONAL'
        zet(golf, Scale=1.6, Distortion=0.0)
        r = n.new('ShaderNodeValToRGB')
        r.color_ramp.interpolation = 'CONSTANT'
        r.color_ramp.elements[0].color = (1, 1, 1, 1)
        r.color_ramp.elements[1].position = 0.5
        r.color_ramp.elements[1].color = k
        l.new(coord.outputs["Object"], golf.inputs["Vector"])
        l.new(golf.outputs["Fac"], r.inputs["Fac"])
        l.new(r.outputs["Color"], b.inputs["Base Color"])
    elif soort == "GELEI":
        mat, b = materialen.principled("Gelei", **{"Base Color": k, "Roughness": 0.05, "IOR": 1.35,
                                                   "Transmission Weight": 1.0, "Coat Weight": 0.5})
        mat.use_raytrace_refraction = True
        mat.surface_render_method = 'DITHERED'
    else:  # GLITTER
        mat, b = materialen.principled("Glitter", **{"Base Color": k, "Metallic": 1.0})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        vor = n.new('ShaderNodeTexVoronoi')
        zet(vor, Scale=140.0)
        kaart = n.new('ShaderNodeMapRange')
        zet(kaart, **{"To Min": 0.05, "To Max": 0.45})
        bump = n.new('ShaderNodeBump')
        zet(bump, Strength=0.35)
        l.new(vor.outputs["Distance"], kaart.inputs["Value"])
        l.new(kaart.outputs["Result"], b.inputs["Roughness"])
        l.new(vor.outputs["Color"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return mat


# --- bouwen --------------------------------------------------------------------------------

def bouw(naam):
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, look='AgX - Punchy')
    sc["cc_id"] = ID
    g = instellingen(sc)
    basis.wereldkleur(sc, (0.05, 0.03, 0.12), 1.0)
    sc.eevee.use_raytracing = True  # nodig voor Gelei (breking) en mooie reflecties in Chroom

    obj = naammod.naam_mesh(sc, naam, naam, "TitanOne-Regular.ttf", breedte=4.2, hoogte=1.35,
                            extrude=0.07, bevel=0.015, remesh=True, doel_vertices=6000, spatiering=1.2)
    obj.location = (0, 0, NAAM_Z)
    g.naam_obj = obj
    zs = [v.co.z for v in obj.data.vertices]
    g.druk_schaal = min(2.2, max(0.6, 0.88 / max(max(zs) - min(zs), 1e-3)))

    mod = obj.modifiers.new("Cloth", 'CLOTH')
    s = mod.settings
    s.quality = 5
    s.use_pressure = True
    s.pressure_factor = 1.0
    s.bending_stiffness = 0.5
    s.use_internal_springs = False
    s.shrink_min = 0.0
    mod.collision_settings.use_self_collision = False
    mod.collision_settings.distance_min = 0.01
    mod.point_cache.frame_start = 1
    mod.point_cache.frame_end = EIND

    # Decor en vloer: de vloer botst (Collision), zodat de naam met Gravity op de grond ploft.
    decor = basis.decor(sc, "Studio", wand=3.2)
    decor_mat, b = materialen.principled("Studio", **{"Base Color": (0.035, 0.018, 0.16, 1), "Roughness": 0.5})
    decor.data.materials.append(decor_mat)
    decor.modifiers.new("Collision", 'COLLISION')
    decor.collision.thickness_outer = 0.02

    midden = basis.doel(sc, "Kijkpunt", (0, 0, NAAM_Z - 0.1))
    basis.camera(sc, "Camera", (0, -8.2, 2.5), midden, lens=50)
    basis.lamp(sc, "Licht 1", 'AREA', (-3.2, -4.0, 4.6), 900, (1.0, 0.95, 0.9), midden, grootte=3.0)
    basis.lamp(sc, "Licht 2", 'AREA', (3.4, 2.4, 3.6), 700, (0.55, 0.75, 1.0), midden, grootte=2.0)
    basis.lamp(sc, "Licht 3", 'AREA', (4.0, -4.5, 1.2), 220, (1.0, 0.7, 0.85), midden, grootte=3.0)
    spot = basis.lamp(sc, "Licht achtergrond", 'SPOT', (0, -1.0, 6.5), 900, (0.9, 0.5, 1.0), None, grootte=0.5)
    spot.data.spot_size = math.radians(70)
    spot.data.spot_blend = 0.8
    spot.rotation_euler = (math.radians(-28), 0, 0)

    _confetti(sc)

    g.materiaal = "BALLON"
    _bij_materiaal(g, None)
    _bij_physics(g, None)
    return sc


def _confetti(sc):
    """Een onzichtbare bol achter de naam spuit op het hoogtepunt honderden snippers omhoog en naar achter."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.35)
    bron = basis.mesh_object(sc, "Confetti-kanon", bm)
    bron.location = (0, 0.7, NAAM_Z)
    bron.show_instancer_for_render = False
    bron.show_instancer_for_viewport = False

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.y *= 0.55
    snipper = basis.mesh_object(sc, "Confetti-snipper", bm)
    snipper.data.materials.append(materialen.confetti())
    snipper.location = (0, 30, -30)  # het origineel staat ver uit beeld
    snipper.hide_render = True
    snipper.hide_viewport = True

    ps_mod = bron.modifiers.new("Confetti", 'PARTICLE_SYSTEM')
    p = ps_mod.particle_system.settings
    p.name = "Confetti"
    p.count = 700
    p.frame_start = PIEK - 3
    p.frame_end = PIEK + 3
    p.lifetime = 200
    p.emit_from = 'FACE'
    p.distribution = 'RAND'
    p.normal_factor = 4.2
    p.object_align_factor = (0, 2.2, 3.0)   # vooral omhoog en naar achteren: achter de naam
    p.factor_random = 2.0
    p.mass = 0.02
    p.drag_factor = 0.5
    p.brownian_factor = 0.6
    p.damping = 0.05
    p.effector_weights.gravity = 0.35
    p.render_type = 'OBJECT'
    p.instance_object = snipper
    p.particle_size = 0.07
    p.size_random = 0.5
    p.use_rotations = True
    p.rotation_mode = 'NOR'
    p.rotation_factor_random = 1.0
    p.phase_factor_random = 2.0
    p.angular_velocity_mode = 'RAND'
    p.angular_velocity_factor = 12.0
    p.display_method = 'RENDER'
    p.use_scale_instance = True
    ps_mod.particle_system.point_cache.frame_end = EIND
    ps_mod.particle_system.seed = 7
    return bron


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("Dit is jouw naam in 3D. Druk onderin op ▶ (of op de spatiebalk) en kijk wat er gebeurt.",
         lambda v: v.afgespeeld(24),
         blender="de Timeline onderin laat de animatie lopen: 24 beelden per seconde.",
         markeer={"play"}, tab='PHYSICS'),
    Stap("Je naam is een ballon! Zet Pressure hoger om hem harder op te blazen, of onder nul om hem leeg te laten lopen. Speel daarna weer af.",
         lambda v: v.veranderd("pressure", "leeglopen") and v.afgespeeld(20),
         blender="Physics-tab ▸ Cloth ▸ Pressure. Cloth simuleert stof; met Pressure zit er lucht in.",
         markeer={"pressure"}, tab='PHYSICS'),
    Stap("Verander nog een natuurwet. Zet Gravity op 1 en je naam valt op de grond. Of probeer Vertex Mass of Tension. Speel weer af.",
         lambda v: v.veranderd("gravity", "mass", "tension", "air") and v.afgespeeld(20),
         blender="Gravity 1 = de aarde, 0 = de ruimte. Blender rekent elk frame uit hoe het rubber beweegt.",
         markeer={"gravity", "mass", "tension"}, tab='PHYSICS'),
    Stap("Geef je naam een materiaal: kies Chroom, Goud, Snoep, Gelei of Glitter. Bij sommige kies je ook een kleur.",
         lambda v: v.veranderd("materiaal", "kleur"),
         blender="daar bouw je zo'n materiaal zelf met nodes, in de Shader Editor.",
         markeer={"materiaal"}, tab='MATERIAL'),
    Stap("Tevreden? Druk rechtsboven op Render. Blender maakt een filmpje, met confetti op het hoogtepunt!",
         lambda v: v.gerenderd,
         blender="Renderen = het eindbeeld laten uitrekenen. Eevee doet licht, schaduw en reflecties in een paar tellen.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Gelukt! Je filmpje staat in de map Comic Con. Klik bovenin op 2 Comic voor de volgende scène."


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


class COMICCON_PT_opblazen_cloth(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "physics"
    bl_label = "Cloth"

    @classmethod
    def poll(cls, context):
        return _hier(context)

    def draw_header(self, context):
        self.layout.label(text="", icon='MOD_CLOTH')

    def draw(self, context):
        _uitleg(self.layout, ["Cloth rekent uit hoe stof beweegt.", "Hier zit er lucht in: een ballon."])


class COMICCON_PT_opblazen_pressure(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_opblazen_cloth"
    bl_label = "Pressure"

    @classmethod
    def poll(cls, context):
        return _hier(context)

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "pressure", m, slider=True)
        _prop(layout, g, "leeglopen", m)
        _uitleg(layout, ["Hoger = dikker.", "Onder nul = leeglopen."])


class COMICCON_PT_opblazen_eigenschappen(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_opblazen_cloth"
    bl_label = "Physical Properties"

    @classmethod
    def poll(cls, context):
        return _hier(context)

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "mass", m, slider=True)
        _prop(layout, g, "air", m, slider=True)
        _uitleg(layout, ["Zwaar = traag opblazen.", "Luchtweerstand hoog = alsof het stroop is."])


class COMICCON_PT_opblazen_stiffness(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_opblazen_cloth"
    bl_label = "Stiffness"

    @classmethod
    def poll(cls, context):
        return _hier(context)

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "tension", m, slider=True)
        _uitleg(layout, ["Laag = slap en wiebelig, hoog = stug."])


class COMICCON_PT_opblazen_field(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_opblazen_cloth"
    bl_label = "Field Weights"

    @classmethod
    def poll(cls, context):
        return _hier(context)

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "gravity", m, slider=True)
        _uitleg(layout, ["1 = de aarde, 0 = gewichtloos."])


class COMICCON_PT_opblazen_materiaal(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "material"
    bl_label = "Material"

    @classmethod
    def poll(cls, context):
        return _hier(context)

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "materiaal" in m
        kol.scale_y = 1.3
        kol.prop(g, "materiaal", expand=True)
        if g.materiaal in MET_KLEUR:
            rij = layout.row()
            rij.alert = "materiaal" in m
            rij.prop(g, "kleur")
        _uitleg(layout, ["Een materiaal bepaalt hoe licht", "op je naam valt: glans, kleur, doorzichtig."])


PANELS = (COMICCON_PT_opblazen_cloth, COMICCON_PT_opblazen_pressure, COMICCON_PT_opblazen_eigenschappen,
          COMICCON_PT_opblazen_stiffness, COMICCON_PT_opblazen_field, COMICCON_PT_opblazen_materiaal)
PROPS = (("cc_opblazen", CC_Opblazen),)
