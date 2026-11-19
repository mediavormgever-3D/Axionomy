# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 3, Desintegreren: je naam valt uiteen in gloeiende scherven en stof, als bij een vingerknip.

Echte Blender-onderdelen:
- een particle system op de naam (Emit From Faces) met de Explode-modifier: elk stukje van de naam
  vliegt weg met de particle die het dichtst bij ligt. Minder particles (Number) = grotere stukken;
- een Blend-texture op het particle system met Influence ▸ Time: die bepaalt welk stukje wanneer
  loslaat, zodat de naam van links naar rechts (of van boven, of vanuit het midden) vergaat;
- een tweede particle system (gloeiend stof) met dezelfde texture;
- een Force Field (Wind, Vortex, Turbulence of een 'zwart gat': Force met negatieve Strength).
In het materiaal loopt een gloeiende rand mee met de golf (Generated-coördinaten en een Value-node
met keyframes).
"""

import math

import bmesh
import bpy
from mathutils import Vector

from .. import materialen, naam as naammod
from ..materialen import zet
from ..stappen import Stap
from . import basis

ID = "desintegreren"
NUMMER = 3
TITEL = "Desintegreren"
UITLEG = "Particles: je naam valt uiteen"
EIND = 120
GOLF_BEGIN = 16     # eerste stukje laat los
GOLF_EIND = 76      # laatste stukje laat los
PIEK = 46
VIDEO = True
PIN = "naam"
TABS = {'PHYSICS', 'PARTICLES', 'MATERIAL', 'RENDER'}
EERSTE_TAB = 'PHYSICS'
NAAM_HOOGTE = 1.7


def instellingen(sc):
    return sc.cc_desintegreren


VELD_ITEMS = [
    ("WIND", "Wind", "Blaast alles schuin omhoog weg", 'FORCE_WIND', 0),
    ("VORTEX", "Vortex", "Een draaikolk: alles draait rond", 'FORCE_VORTEX', 1),
    ("TURBULENCE", "Turbulence", "Wild en onvoorspelbaar, zoals rook", 'FORCE_TURBULENCE', 2),
    ("ZWART_GAT", "Zwart gat", "Alles wordt naar één punt gezogen (Force met negatieve Strength)", 'FORCE_FORCE', 3),
]
STANDAARD_STERKTE = {"WIND": 3.0, "VORTEX": 6.0, "TURBULENCE": 8.0, "ZWART_GAT": 12.0}

RICHTING_ITEMS = [
    ("LINKS", "Van links", "Je naam vergaat van links naar rechts", 'FORWARD', 0),
    ("RECHTS", "Van rechts", "Van rechts naar links", 'BACK', 1),
    ("BOVEN", "Van boven", "Van boven naar beneden", 'SORT_ASC', 2),
    ("ONDER", "Van onder", "Van beneden naar boven", 'SORT_DESC', 3),
]

MATERIAAL_ITEMS = [
    ("STEEN", "Steen", "Donkere steen", 'MOD_BUILD', 0),
    ("GOUD", "Goud", "Glanzend goud", 'SOLO_ON', 1),
    ("CHROOM", "Chroom", "Spiegelend metaal", 'NODE_MATERIAL', 2),
    ("MARMER", "Marmer", "Wit marmer met aderen", 'TEXTURE', 3),
]


# --- eigenschappen -------------------------------------------------------------------------

def _terug_naar_begin(sc):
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


def _psys(obj, naam):
    for ps in obj.particle_systems:
        if ps.name == naam:
            return ps
    return None


def _bij_veld(self, context):
    self["sterkte"] = STANDAARD_STERKTE[self.veld]
    zet_veld(self.id_data)
    _terug_naar_begin(self.id_data)


def _bij_sterkte(self, context):
    zet_veld(self.id_data)
    _terug_naar_begin(self.id_data)


def _bij_aantal(self, context):
    obj = self.naam_obj
    ps = _psys(obj, "Stukjes") if obj else None
    if ps is not None:
        ps.settings.count = self.aantal
    _terug_naar_begin(self.id_data)


def _bij_richting(self, context):
    zet_richting(self.id_data)
    _bij_materiaal(self, context)
    _terug_naar_begin(self.id_data)


def _bij_materiaal(self, context):
    sc = self.id_data
    obj = self.naam_obj
    if obj is None:
        return
    mat = naam_materiaal(self.materiaal, self.gloed, self.richting)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    stof = self.stof_obj
    if stof is not None:
        ps = _psys(stof, "Stof")
        if ps is not None and ps.settings.instance_object is not None:
            vonk = ps.settings.instance_object
            vonk.data.materials.clear()
            vonk.data.materials.append(materialen.emissie("Vonk", self.gloed, 30.0))


class CC_Desintegreren(bpy.types.PropertyGroup):
    naam_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    stof_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    veld_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    gat_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    vlakken: bpy.props.IntProperty(options={'HIDDEN'})
    veld: bpy.props.EnumProperty(name="Force Field", items=VELD_ITEMS, default="WIND", update=_bij_veld)
    sterkte: bpy.props.FloatProperty(
        name="Strength", description="Hoe hard het Force Field duwt (of zuigt)",
        default=STANDAARD_STERKTE["WIND"], min=0.0, max=40.0, soft_max=25.0, step=50, precision=1,
        update=_bij_sterkte)
    aantal: bpy.props.IntProperty(
        name="Number", description="Hoeveel particles. Elke particle neemt een stukje van je naam mee: "
        "weinig = grote brokken, veel = fijn stof",
        default=2000, min=50, max=12000, soft_max=8000, update=_bij_aantal)
    richting: bpy.props.EnumProperty(name="Richting", items=RICHTING_ITEMS, default="LINKS", update=_bij_richting)
    materiaal: bpy.props.EnumProperty(name="Materiaal", items=MATERIAAL_ITEMS, default="STEEN",
                                      update=_bij_materiaal)
    gloed: bpy.props.FloatVectorProperty(name="Gloed", subtype='COLOR', size=3, min=0, max=1,
                                         default=(1.0, 0.32, 0.04), update=_bij_materiaal)


# --- materiaal -----------------------------------------------------------------------------

def _golfwaarde(n, l, richting):
    """0..1: wanneer dit stukje loslaat, zoals de Blend-texture van het particle system het rekent."""
    tc = n.new('ShaderNodeTexCoord')
    gen = tc.outputs["Generated"]
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(gen, sep.inputs[0])
    if richting == "LINKS":
        return sep.outputs["X"]
    if richting == "ONDER":
        return sep.outputs["Z"]
    omkeer = n.new('ShaderNodeMath')
    omkeer.operation = 'SUBTRACT'
    omkeer.inputs[0].default_value = 1.0
    l.new(sep.outputs["X" if richting == "RECHTS" else "Z"], omkeer.inputs[1])
    return omkeer.outputs["Value"]


def naam_materiaal(soort, gloed, richting):
    if soort == "GOUD":
        mat, b = materialen.principled("Naam", **{"Base Color": (1.0, 0.66, 0.22, 1), "Metallic": 1.0, "Roughness": 0.18})
    elif soort == "CHROOM":
        mat, b = materialen.principled("Naam", **{"Base Color": (0.9, 0.92, 0.95, 1), "Metallic": 1.0, "Roughness": 0.06})
    elif soort == "MARMER":
        mat, b = materialen.principled("Naam", **{"Roughness": 0.25, "Coat Weight": 0.4})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        golf = n.new('ShaderNodeTexWave')
        zet(golf, Scale=2.5, Distortion=12.0, Detail=6.0)
        r = materialen.ramp(n, [(0.92, 0.9, 0.86), (0.6, 0.58, 0.55), (0.95, 0.94, 0.9)], interpolatie='LINEAR')
        l.new(golf.outputs["Fac"], r.inputs["Fac"])
        l.new(r.outputs["Color"], b.inputs["Base Color"])
    else:
        mat, b = materialen.principled("Naam", **{"Base Color": (0.06, 0.055, 0.05, 1), "Roughness": 0.55})
        n, l = mat.node_tree.nodes, mat.node_tree.links
        ruis = n.new('ShaderNodeTexNoise')
        zet(ruis, Scale=18.0, Detail=8.0)
        bump = n.new('ShaderNodeBump')
        zet(bump, Strength=0.3)
        l.new(ruis.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])

    n, l = mat.node_tree.nodes, mat.node_tree.links
    w = _golfwaarde(n, l, richting)
    front = n.new('ShaderNodeValue')
    front.label = "Golf"
    front.outputs[0].default_value = -0.2
    front.outputs[0].keyframe_insert("default_value", frame=GOLF_BEGIN)
    front.outputs[0].default_value = 1.0
    front.outputs[0].keyframe_insert("default_value", frame=GOLF_EIND)
    for fc in basis._fcurves(mat.node_tree):
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    # d = hoe lang geleden dit stukje losliet (in golf-eenheden); voor de golf negatief.
    d = n.new('ShaderNodeMath')
    d.operation = 'SUBTRACT'
    l.new(front.outputs[0], d.inputs[0])
    l.new(w, d.inputs[1])
    voor = n.new('ShaderNodeMapRange')       # de rand vlak vóór de golf gloeit al op
    zet(voor, **{"From Min": -0.04, "From Max": 0.0, "To Min": 0.0, "To Max": 1.0})
    na = n.new('ShaderNodeMapRange')         # losgelaten stukjes koelen af
    zet(na, **{"From Min": 0.0, "From Max": 0.35, "To Min": 1.0, "To Max": 0.0})
    l.new(d.outputs["Value"], voor.inputs["Value"])
    l.new(d.outputs["Value"], na.inputs["Value"])
    samen = n.new('ShaderNodeMath')
    samen.operation = 'MULTIPLY'
    l.new(voor.outputs["Result"], samen.inputs[0])
    l.new(na.outputs["Result"], samen.inputs[1])
    sterk = n.new('ShaderNodeMath')
    sterk.operation = 'MULTIPLY'
    sterk.inputs[1].default_value = 22.0
    l.new(samen.outputs["Value"], sterk.inputs[0])
    zet(b, **{"Emission Color": materialen.kleur4(gloed)})
    l.new(sterk.outputs["Value"], b.inputs["Emission Strength"])
    return mat


# --- bouwen --------------------------------------------------------------------------------

def _scherpe_naam(sc, naam):
    """Naam als mesh met scherpe randen en gelijke vlakjes (Remesh ▸ Sharp): goede scherven."""
    obj = naammod.naam_mesh(sc, naam, naam, "Anton-Regular.ttf", breedte=4.8, hoogte=NAAM_HOOGTE,
                            extrude=0.14, bevel=0.006, spatiering=1.08)
    mod = obj.modifiers.new("Remesh", 'REMESH')
    mod.mode = 'SHARP'
    mod.octree_depth = 7
    mod.scale = 0.95
    mod.sharpness = 1.0
    mod.use_remove_disconnected = False
    dg = sc.view_layers[0].depsgraph
    dg.update()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    oud = obj.data
    obj.modifiers.remove(mod)
    obj.data = me
    me.name = naam
    bpy.data.meshes.remove(oud)
    me.shade_flat()
    return obj


def _texture(richting):
    tex = bpy.data.textures.get("Golf") or bpy.data.textures.new("Golf", 'BLEND')
    tex.progression = 'LINEAR'
    tex.use_color_ramp = False
    return tex


def _zet_slot(ps, richting):
    p = ps.settings
    slot = p.texture_slots[0] if len(p.texture_slots) and p.texture_slots[0] else p.texture_slots.add()
    slot.texture = _texture(richting)
    slot.texture_coords = 'ORCO'
    slot.use_map_time = True
    slot.use_map_density = False
    slot.mapping_x = 'Z' if richting in {"BOVEN", "ONDER"} else 'X'
    slot.scale = (-1.0 if richting in {"RECHTS", "BOVEN"} else 1.0, 1.0, 1.0)


def zet_richting(sc):
    g = instellingen(sc)
    for obj, naam in ((g.naam_obj, "Stukjes"), (g.stof_obj, "Stof")):
        ps = _psys(obj, naam) if obj else None
        if ps is not None:
            _zet_slot(ps, g.richting)
            ps.settings.frame_start = ps.settings.frame_start   # cache opnieuw


def zet_veld(sc):
    g = instellingen(sc)
    veld = g.veld_obj
    f = veld.field
    midden = Vector((0, 0, NAAM_HOOGTE / 2 + 0.05))
    gat = g.gat_obj
    if gat is not None:
        gat.hide_render = gat.hide_viewport = g.veld != "ZWART_GAT"
    veld.rotation_euler = (0, 0, 0)
    if g.veld == "WIND":
        f.type = 'WIND'
        f.shape = 'PLANE'
        veld.location = (-4.0, 0.0, 0.2)
        veld.rotation_euler = (0, math.radians(62), math.radians(-8))   # blaast naar rechts en omhoog
        f.strength = g.sterkte
        f.flow = 0.0
        f.noise = 0.6
    elif g.veld == "VORTEX":
        f.type = 'VORTEX'
        f.shape = 'POINT'
        veld.location = midden
        f.strength = g.sterkte
        f.noise = 0.3
    elif g.veld == "TURBULENCE":
        f.type = 'TURBULENCE'
        f.shape = 'POINT'
        veld.location = midden
        f.strength = g.sterkte
        f.size = 0.8
        f.noise = 0.0
    else:
        f.type = 'FORCE'
        f.shape = 'POINT'
        veld.location = gat.location if gat is not None else (2.4, 1.2, 2.55)
        f.strength = -g.sterkte
        f.noise = 0.0
    f.falloff_type = 'SPHERE'
    f.falloff_power = 0.0      # even sterk op elke afstand
    f.use_max_distance = False
    f.apply_to_location = True
    # Elke schrijfactie op een particle system zet de cache terug.
    for obj, naam in ((g.naam_obj, "Stukjes"), (g.stof_obj, "Stof")):
        ps = _psys(obj, naam) if obj else None
        if ps is not None:
            ps.settings.effector_weights.all = 1.0


def _stukjes(obj, aantal):
    ps_mod = obj.modifiers.new("Stukjes", 'PARTICLE_SYSTEM')
    ps = ps_mod.particle_system
    ps.name = "Stukjes"
    ps.seed = 3
    p = ps.settings
    p.name = "Stukjes"
    p.count = aantal
    p.frame_start, p.frame_end = GOLF_BEGIN, GOLF_EIND
    p.lifetime = 90
    p.lifetime_random = 0.3
    p.emit_from = 'FACE'
    p.distribution = 'JIT'
    p.use_emit_random = True
    p.normal_factor = 0.12
    p.factor_random = 0.25
    p.effector_weights.gravity = 0.0
    p.drag_factor = 0.15
    p.brownian_factor = 0.15
    p.use_rotations = True
    p.angular_velocity_mode = 'RAND'
    p.angular_velocity_factor = 3.0
    p.render_type = 'NONE'
    p.display_method = 'NONE'
    ps.point_cache.frame_end = EIND
    ex = obj.modifiers.new("Explode", 'EXPLODE')
    ex.show_unborn = True
    ex.show_alive = True
    ex.show_dead = False
    so = obj.modifiers.new("Solidify", 'SOLIDIFY')
    so.thickness = 0.018
    so.offset = -1.0
    return ps


def _stof(sc, naam_obj):
    """Gloeiend stof: een kopie van de naam (zelfde mesh) die alleen particles uitstoot."""
    stof = bpy.data.objects.new("Stof", naam_obj.data)
    stof.location = naam_obj.location
    sc.collection.objects.link(stof)
    stof.show_instancer_for_render = False
    stof.show_instancer_for_viewport = False

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    vonk = basis.mesh_object(sc, "Vonk", bm)
    vonk.location = (0, 50, -50)
    vonk.hide_render = True
    vonk.hide_viewport = True

    ps_mod = stof.modifiers.new("Stof", 'PARTICLE_SYSTEM')
    ps = ps_mod.particle_system
    ps.name = "Stof"
    ps.seed = 11
    p = ps.settings
    p.name = "Stof"
    p.count = 5000
    p.frame_start, p.frame_end = GOLF_BEGIN, GOLF_EIND
    p.lifetime = 55
    p.lifetime_random = 0.6
    p.emit_from = 'FACE'
    p.distribution = 'RAND'
    p.normal_factor = 0.35
    p.factor_random = 0.35
    p.effector_weights.gravity = 0.0
    p.brownian_factor = 0.5
    p.drag_factor = 0.1
    p.render_type = 'OBJECT'
    p.instance_object = vonk
    p.particle_size = 0.008
    p.size_random = 0.7
    p.display_method = 'RENDER'
    ps.point_cache.frame_end = EIND
    return stof


def _zwart_gat(sc):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=0.32)
    gat = basis.mesh_object(sc, "Zwart gat", bm)
    gat.data.shade_smooth()
    gat.location = (2.4, 1.2, 2.55)
    mat, uit = materialen.nieuw("Zwart gat")
    n, l = mat.node_tree.nodes, mat.node_tree.links
    fres = n.new('ShaderNodeLayerWeight')
    zet(fres, Blend=0.15)
    em = n.new('ShaderNodeEmission')
    zet(em, Color=(0.55, 0.3, 1.0, 1.0))
    sterk = n.new('ShaderNodeMath')
    sterk.operation = 'POWER'
    sterk.inputs[1].default_value = 3.0
    l.new(fres.outputs["Facing"], sterk.inputs[0])
    keer = n.new('ShaderNodeMath')
    keer.operation = 'MULTIPLY'
    keer.inputs[1].default_value = 40.0
    l.new(sterk.outputs["Value"], keer.inputs[0])
    l.new(keer.outputs["Value"], em.inputs["Strength"])
    l.new(em.outputs["Emission"], uit.inputs["Surface"])
    gat.data.materials.append(mat)
    return gat


def bouw(naam):
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, look='AgX - Medium High Contrast')
    sc["cc_id"] = ID
    g = instellingen(sc)
    basis.wereldkleur(sc, (0.004, 0.005, 0.009), 1.0)
    sc.eevee.use_raytracing = True

    obj = _scherpe_naam(sc, naam)
    obj.location = (0, 0, NAAM_HOOGTE / 2 + 0.03)
    g.naam_obj = obj
    g.vlakken = len(obj.data.polygons)
    g["aantal"] = max(200, min(4000, g.vlakken // 2))
    _stukjes(obj, g.aantal)
    g.stof_obj = _stof(sc, obj)

    decor = basis.decor(sc, "Studio", wand=6.0)
    decor_mat, _ = materialen.principled("Studio", **{"Base Color": (0.012, 0.012, 0.016, 1), "Roughness": 0.32})
    decor.data.materials.append(decor_mat)

    veld = bpy.data.objects.new("Force Field", None)
    veld.empty_display_size = 0.6
    sc.collection.objects.link(veld)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0], object=veld, active_object=veld,
                                   selected_objects=[veld]):
        bpy.ops.object.forcefield_toggle()
    g.veld_obj = veld
    g.gat_obj = _zwart_gat(sc)

    # Camera schuift langzaam naar voren; licht van opzij en een sterke rand van achter.
    midden = basis.doel(sc, "Kijkpunt", (0.0, 0.0, NAAM_HOOGTE / 2 + 0.25))
    cam = basis.camera(sc, "Camera", (0.6, -10.2, 1.35), midden, lens=40)
    basis.keyframes(cam, "location", [(1, (0.6, -10.2, 1.35)), (EIND, (0.2, -8.6, 1.2))], interpolatie='LINEAR')
    basis.lamp(sc, "Licht 1", 'AREA', (-3.5, -3.0, 3.5), 500, (1.0, 0.92, 0.85), midden, grootte=2.0)
    basis.lamp(sc, "Rand links", 'AREA', (-3.0, 2.5, 2.2), 1400, (0.25, 0.55, 1.0), midden, grootte=1.0)
    basis.lamp(sc, "Rand rechts", 'AREA', (3.2, 2.5, 2.4), 1400, (1.0, 0.45, 0.2), midden, grootte=1.0)
    basis.lamp(sc, "Onder", 'AREA', (0.0, -3.0, 0.2), 120, (0.8, 0.85, 1.0), midden, grootte=4.0)

    zet_richting(sc)
    zet_veld(sc)
    _bij_materiaal(g, None)
    return sc


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("Je naam valt zo uit elkaar. Druk onderin op ▶ (of op de spatiebalk) en kijk wat er gebeurt.",
         lambda v: v.afgespeeld(45),
         blender="duizenden particles nemen elk een stukje van je naam mee: de Explode-modifier.",
         markeer={"play"}, tab='PHYSICS'),
    Stap("Kies een ander Force Field: Vortex, Turbulence of een Zwart gat. Zet de Strength hoger en speel weer af.",
         lambda v: v.veranderd("veld", "sterkte") and v.afgespeeld(30),
         blender="Add ▸ Force Field. Particles voelen elk Force Field in de scène.",
         markeer={"veld", "sterkte"}, tab='PHYSICS'),
    Stap("Kies hoeveel stukken er wegvliegen met Number, en waar het begint. Speel weer af.",
         lambda v: v.veranderd("aantal", "richting") and v.afgespeeld(30),
         blender="Particles-tab ▸ Emission ▸ Number. Een texture met Influence ▸ Time bepaalt wanneer elk stukje loslaat.",
         markeer={"aantal", "richting"}, tab='PARTICLES'),
    Stap("Kies waar je naam van gemaakt is en welke kleur de gloed heeft.",
         lambda v: v.veranderd("materiaal", "gloed"),
         blender="de gloed loopt mee met de golf: een Value-node met keyframes in de Shader Editor.",
         markeer={"materiaal", "gloed"}, tab='MATERIAL'),
    Stap("Klaar? Druk rechtsboven op Render. Blender maakt een filmpje van je naam die vergaat.",
         lambda v: v.gerenderd,
         blender="eerst rekent Blender alle particles uit (bake), dan rendert Eevee elk frame.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Vergaan! Je filmpje staat in de map Comic Con. Kies bovenin een volgende scène."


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


class COMICCON_PT_des_veld(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_label = "Force Field"

    def draw_header(self, context):
        self.layout.label(text="", icon='FORCE_WIND')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "veld" in m
        kol.scale_y = 1.3
        kol.prop(g, "veld", expand=True)
        _prop(layout, g, "sterkte", m, slider=True)
        _uitleg(layout, ["Een Force Field duwt alle particles.", "Het zwarte gat zuigt: negatieve Strength."])


class COMICCON_PT_des_emission(_Panel, bpy.types.Panel):
    bl_context = "particle"
    bl_label = "Emission"

    def draw_header(self, context):
        self.layout.label(text="", icon='PARTICLES')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        _prop(layout, g, "aantal", m, slider=True)
        _uitleg(layout, [f"Je naam heeft {g.vlakken} vlakjes.", "Weinig particles = grote brokken."])
        layout.separator()
        kol = layout.column()
        kol.alert = "richting" in m
        kol.label(text="Texture ▸ Influence ▸ Time")
        kol.prop(g, "richting", expand=True)


class COMICCON_PT_des_materiaal(_Panel, bpy.types.Panel):
    bl_context = "material"
    bl_label = "Material"

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "materiaal" in m
        kol.scale_y = 1.2
        kol.prop(g, "materiaal", expand=True)
        rij = layout.row()
        rij.alert = "gloed" in m
        rij.prop(g, "gloed")
        _uitleg(layout, ["De gloed is Emission: licht dat", "het materiaal zelf geeft."])


PANELS = (COMICCON_PT_des_veld, COMICCON_PT_des_emission, COMICCON_PT_des_materiaal)
PROPS = (("cc_desintegreren", CC_Desintegreren),)
