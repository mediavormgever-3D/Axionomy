# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 5, Vuur: je naam in vlammen. Een echte vuursimulatie met Mantaflow.

De naam is een Fluid Flow (Fire, Inflow, uit het oppervlak); een kubus eromheen is het Fluid
Domain (Gas). Blender rekent per frame uit hoe hitte opstijgt, brandstof verbrandt en rook wervelt.
Het vuur zelf is een Principled Volume met Blackbody: de temperatuur bepaalt de kleur; Blackbody
Tint kleurt het (blauw gas, groen, paars). Een Force Field (Wind) blaast de vlammen opzij.

De cache staat in de tijdelijke map (bij Start-ComicCon.bat: %APPDATA%\\Axionomy\\ComicCon\\tmp),
elke bezoeker een eigen map; oude mappen van deze scène ruimen we bij het bouwen op.
"""

import math
import os
import shutil
import tempfile
import uuid

import bmesh
import bpy

from .. import instellingen as inst, materialen, naam as naammod
from ..materialen import zet
from ..stappen import Stap
from . import basis

ID = "vuur"
NUMMER = 5
TITEL = "Vuur"
UITLEG = "Mantaflow: je naam in vlammen"
EIND = 96
PIEK = 66
VIDEO = True
PIN = "naam"
TABS = {'PHYSICS', 'MATERIAL', 'RENDER'}
EERSTE_TAB = 'PHYSICS'
CACHE_VOORVOEGSEL = "comiccon_vuur_"
NAAM_HOOGTE = 1.3

SOORT_ITEMS = [
    ("KAMPVUUR", "Kampvuur", "Gewoon oranje vuur", 'LIGHT_POINT', 0),
    ("BLAUW", "Blauw", "Heet blauw, zoals een gasvlam", 'LIGHT_SUN', 1),
    ("GROEN", "Groen", "Giftig groen", 'OUTLINER_OB_FORCE_FIELD', 2),
    ("PAARS", "Paars", "Magisch paars", 'SHADERFX', 3),
]
# Emission-kleur (None = Blackbody: de temperatuur bepaalt de kleur), sterkte, kleur van de flakkerlamp.
# Blackbody Tint kleurt alleen bij: oranje × blauw wordt bruin, geen blauw (gezien op een schermafdruk).
SOORTEN = {
    "KAMPVUUR": (None, 2.2, (1.0, 0.42, 0.08)),
    "BLAUW": ((0.1, 0.4, 1.0), 9.0, (0.25, 0.5, 1.0)),
    "GROEN": ((0.2, 1.0, 0.15), 8.0, (0.35, 1.0, 0.25)),
    "PAARS": ((0.7, 0.15, 1.0), 9.0, (0.7, 0.3, 1.0)),
}


def instellingen(sc):
    return sc.cc_vuur


def _fluid(obj):
    return next((m for m in obj.modifiers if m.type == 'FLUID'), None) if obj else None


def _opnieuw(sc):
    """Vuur opnieuw laten uitrekenen vanaf frame 1."""
    g = instellingen(sc)
    mod = _fluid(g.domein_obj)
    if mod is not None:
        d = mod.domain_settings
        d.flame_vorticity = d.flame_vorticity   # elke schrijfactie op het domein zet de cache terug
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


def _bij_physics(self, context):
    zet_physics(self.id_data)
    _opnieuw(self.id_data)


def _bij_soort(self, context):
    zet_kleur(self.id_data)


class CC_Vuur(bpy.types.PropertyGroup):
    naam_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    domein_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    wind_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    lamp_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    soort: bpy.props.EnumProperty(name="Vuur", items=SOORT_ITEMS, default="KAMPVUUR", update=_bij_soort)
    fuel: bpy.props.FloatProperty(
        name="Fuel", description="Hoeveel brandstof er uit je naam komt. Meer = hogere vlammen",
        default=2.2, min=0.3, max=5.0, step=10, precision=1, update=_bij_physics)
    vorticity: bpy.props.FloatProperty(
        name="Vorticity", description="Hoeveel de vlammen wervelen. Hoog = wild en krullend",
        default=0.9, min=0.0, max=3.0, step=10, precision=2, update=_bij_physics)
    wind: bpy.props.FloatProperty(
        name="Strength", description="Hoe hard de wind van links waait. 0 = windstil",
        default=0.0, min=0.0, max=12.0, step=50, precision=1, update=_bij_physics)


# --- materialen ----------------------------------------------------------------------------

def vuur_materiaal(soort):
    kleur, sterkte, _ = SOORTEN[soort]
    mat, uit = materialen.nieuw("Vuur")
    n, l = mat.node_tree.nodes, mat.node_tree.links
    pv = n.new('ShaderNodeVolumePrincipled')
    pv.inputs["Density"].default_value = 3.0
    pv.inputs["Color"].default_value = (0.06, 0.06, 0.07, 1)
    if kleur is None:
        pv.inputs["Blackbody Intensity"].default_value = sterkte
    else:
        # Gekleurd vuur: Emission zo sterk als de vlam (Attribute 'flame' van Mantaflow).
        pv.inputs["Blackbody Intensity"].default_value = 0.0
        pv.inputs["Emission Color"].default_value = (*kleur, 1.0)
        vlam = n.new('ShaderNodeAttribute')
        vlam.attribute_name = "flame"
        keer = n.new('ShaderNodeMath')
        keer.operation = 'MULTIPLY'
        keer.inputs[1].default_value = sterkte
        l.new(vlam.outputs["Fac"], keer.inputs[0])
        l.new(keer.outputs["Value"], pv.inputs["Emission Strength"])
    l.new(pv.outputs["Volume"], uit.inputs["Volume"])
    return mat


def houtskool():
    """Zwart, met gloeiende scheuren die tijdens het branden feller worden (keyframes)."""
    mat, b = materialen.principled("Houtskool", **{"Base Color": (0.018, 0.016, 0.014, 1), "Roughness": 0.85})
    n, l = mat.node_tree.nodes, mat.node_tree.links
    vor = n.new('ShaderNodeTexVoronoi')
    vor.feature = 'DISTANCE_TO_EDGE'
    zet(vor, Scale=7.0, Randomness=1.0)
    kaart = n.new('ShaderNodeMapRange')
    zet(kaart, **{"From Min": 0.0, "From Max": 0.025, "To Max": 0.0})
    kaart.inputs["To Min"].default_value = 0.0
    kaart.inputs["To Min"].keyframe_insert("default_value", frame=1)
    kaart.inputs["To Min"].default_value = 30.0
    kaart.inputs["To Min"].keyframe_insert("default_value", frame=50)
    l.new(vor.outputs["Distance"], kaart.inputs["Value"])
    zet(b, **{"Emission Color": (1.0, 0.32, 0.04, 1)})
    l.new(kaart.outputs["Result"], b.inputs["Emission Strength"])
    return mat


# --- instellen -----------------------------------------------------------------------------

def zet_physics(sc):
    g = instellingen(sc)
    flow = _fluid(g.naam_obj)
    if flow is not None:
        flow.flow_settings.fuel_amount = g.fuel
    dom = _fluid(g.domein_obj)
    if dom is not None:
        dom.domain_settings.flame_vorticity = g.vorticity
    if g.wind_obj is not None:
        g.wind_obj.field.strength = g.wind


def zet_kleur(sc):
    g = instellingen(sc)
    if g.domein_obj is not None:
        g.domein_obj.data.materials.clear()
        g.domein_obj.data.materials.append(vuur_materiaal(g.soort))
    if g.lamp_obj is not None:
        g.lamp_obj.data.color = SOORTEN[g.soort][2]
    # De sintels in de letters gloeien in dezelfde kleur als het vuur.
    mats = g.naam_obj.data.materials if g.naam_obj is not None else []
    for mat in mats:
        for node in mat.node_tree.nodes if mat and mat.node_tree else []:
            if node.type == 'BSDF_PRINCIPLED':
                node.inputs["Emission Color"].default_value = (*SOORTEN[g.soort][2], 1.0)


def _ruim_oude_caches_op():
    """Oude cachemappen van deze scène weg (alleen mappen die wij maakten, in de tijdelijke map)."""
    tmp = tempfile.gettempdir()
    try:
        namen = os.listdir(tmp)
    except OSError:
        return
    for naam in namen:
        if naam.startswith(CACHE_VOORVOEGSEL):
            shutil.rmtree(os.path.join(tmp, naam), ignore_errors=True)


# --- bouwen --------------------------------------------------------------------------------

def bouw(naam):
    _ruim_oude_caches_op()
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, look='AgX - Punchy')
    sc["cc_id"] = ID
    g = instellingen(sc)
    basis.wereldkleur(sc, (0.004, 0.004, 0.008), 1.0)
    e = sc.eevee
    e.volumetric_tile_size = '2'
    e.volumetric_samples = 96
    e.volumetric_end = 25.0
    e.use_raytracing = True

    obj = naammod.naam_mesh(sc, naam, naam, "TitanOne-Regular.ttf", breedte=4.4, hoogte=NAAM_HOOGTE,
                            extrude=0.16, bevel=0.01, spatiering=1.15)
    obj.location = (0, 0, NAAM_HOOGTE / 2 + 0.02)
    obj.data.materials.append(houtskool())
    g.naam_obj = obj
    fm = obj.modifiers.new("Fluid", 'FLUID')
    fm.fluid_type = 'FLOW'
    fl = fm.flow_settings
    fl.flow_type = 'FIRE'
    fl.flow_behavior = 'INFLOW'
    fl.flow_source = 'MESH'
    fl.surface_distance = 0.09
    fl.temperature = 1.6
    fl.fuel_amount = g.fuel

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    dom = basis.mesh_object(sc, "Vuur", bm)
    dom.location = (0, 0.05, 2.05)
    dom.scale = (5.4, 1.25, 4.1)
    dmod = dom.modifiers.new("Fluid", 'FLUID')
    dmod.fluid_type = 'DOMAIN'
    d = dmod.domain_settings
    d.domain_type = 'GAS'
    d.resolution_max = inst.VUUR_RESOLUTIE
    d.use_adaptive_domain = False
    d.cache_type = 'REPLAY'
    d.cache_directory = os.path.join(tempfile.gettempdir(), CACHE_VOORVOEGSEL + uuid.uuid4().hex[:8])
    d.cache_frame_start, d.cache_frame_end = 1, EIND
    d.vorticity = 0.15
    d.flame_vorticity = g.vorticity
    d.beta = 2.2
    d.alpha = 0.0
    d.flame_max_temp = 3.0
    d.burning_rate = 0.75
    d.flame_smoke = 0.45
    d.use_dissolve_smoke = True
    d.dissolve_speed = 25
    g.domein_obj = dom

    wind = bpy.data.objects.new("Wind", None)
    wind.empty_display_size = 0.6
    sc.collection.objects.link(wind)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0], object=wind, active_object=wind,
                                   selected_objects=[wind]):
        bpy.ops.object.forcefield_toggle()
    wind.field.type = 'WIND'
    wind.field.shape = 'PLANE'
    wind.field.strength = 0.0
    wind.field.noise = 0.5
    wind.location = (-3.5, 0, 1.5)
    wind.rotation_euler = (0, math.radians(90), 0)   # blaast naar rechts (+X)
    g.wind_obj = wind

    decor = basis.decor(sc, "Studio", wand=4.0)
    decor_mat, _ = materialen.principled("Studio", **{"Base Color": (0.02, 0.018, 0.018, 1), "Roughness": 0.3})
    decor.data.materials.append(decor_mat)

    # Een flakkerende lamp bij de naam: het vuur zelf verlicht de vloer niet in Eevee.
    lamp = basis.lamp(sc, "Vuurgloed", 'POINT', (0, 0.5, 1.7), 650, SOORTEN["KAMPVUUR"][2], None, grootte=1.5)
    lamp.data.keyframe_insert("energy", frame=1)
    for fc in basis._fcurves(lamp.data):
        mod = fc.modifiers.new('NOISE')
        mod.scale = 3.0
        mod.strength = 300.0
    g.lamp_obj = lamp

    midden = basis.doel(sc, "Kijkpunt", (0, 0, 1.45))
    cam = basis.camera(sc, "Camera", (0.3, -8.6, 1.35), midden, lens=35)
    basis.keyframes(cam, "location", [(1, (0.3, -8.6, 1.35)), (EIND, (0.1, -7.6, 1.3))], interpolatie='LINEAR')
    basis.lamp(sc, "Licht 1", 'AREA', (-3.0, -4.0, 3.0), 120, (0.7, 0.8, 1.0), midden, grootte=3.0)

    zet_physics(sc)
    zet_kleur(sc)
    return sc


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("Je naam vliegt zo in brand. Druk onderin op ▶. De eerste keer rekent Blender het vuur nog uit, dat gaat langzaam.",
         lambda v: v.afgespeeld(30),
         blender="Mantaflow rekent in elk vakje van de kubus uit hoe hitte opstijgt en brandstof verbrandt.",
         markeer={"play"}, tab='PHYSICS'),
    Stap("Kies een andere kleur vuur: Blauw, Groen of Paars.",
         lambda v: v.veranderd("soort"),
         blender="het vuur is een Volume-materiaal. Blackbody maakt van temperatuur een kleur; gekleurd vuur is Emission.",
         markeer={"soort"}, tab='MATERIAL'),
    Stap("Maak het vuur groter met Fuel, of wilder met Vorticity. Speel weer af.",
         lambda v: v.veranderd("fuel", "vorticity") and v.afgespeeld(25),
         blender="Fuel zit bij de Flow (je naam), Vorticity bij het Domain (de kubus).",
         markeer={"fuel", "vorticity"}, tab='PHYSICS'),
    Stap("Laat de wind waaien: zet Strength hoger en speel af.",
         lambda v: v.veranderd("wind") and v.afgespeeld(25),
         blender="de wind is een Force Field. Rook en vuur voelen het, net als particles en Rigid Bodies.",
         markeer={"wind"}, tab='PHYSICS'),
    Stap("Heet! Druk rechtsboven op Render. Blender rekent het vuur af en maakt er een filmpje van.",
         lambda v: v.gerenderd,
         blender="Eevee rendert het volume: licht dat door rook en vuur schijnt.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Op en top heet! Je filmpje staat in de map Comic Con. Kies bovenin een andere scène."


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


class COMICCON_PT_vuur_fluid(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_label = "Fluid"

    def draw_header(self, context):
        self.layout.label(text="", icon='MOD_FLUIDSIM')

    def draw(self, context):
        g = instellingen(context.scene)
        d = _fluid(g.domein_obj)
        res = d.domain_settings.resolution_max if d else 0
        _uitleg(self.layout, ["Je naam: Flow (Fire). De kubus: Domain (Gas).",
                              f"Resolution Divisions: {res}"])


class COMICCON_PT_vuur_flow(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_vuur_fluid"
    bl_label = "Flow Source"

    def draw(self, context):
        g, m = instellingen(context.scene), _markeer(context)
        _prop(self.layout, g, "fuel", m, slider=True)


class COMICCON_PT_vuur_domain(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_parent_id = "COMICCON_PT_vuur_fluid"
    bl_label = "Fire"

    def draw(self, context):
        g, m = instellingen(context.scene), _markeer(context)
        _prop(self.layout, g, "vorticity", m, slider=True)


class COMICCON_PT_vuur_wind(_Panel, bpy.types.Panel):
    bl_context = "physics"
    bl_label = "Force Field: Wind"

    def draw_header(self, context):
        self.layout.label(text="", icon='FORCE_WIND')

    def draw(self, context):
        g, m = instellingen(context.scene), _markeer(context)
        _prop(self.layout, g, "wind", m, slider=True)
        _uitleg(self.layout, ["Waait van links naar rechts."])


class COMICCON_PT_vuur_materiaal(_Panel, bpy.types.Panel):
    bl_context = "material"
    bl_label = "Volume"

    def draw(self, context):
        g, m = instellingen(context.scene), _markeer(context)
        kol = self.layout.column()
        kol.alert = "soort" in m
        kol.scale_y = 1.3
        kol.prop(g, "soort", expand=True)
        _uitleg(self.layout, ["Principled Volume: Blackbody of Emission.", "Dit hoeft niet opnieuw uitgerekend."])


PANELS = (COMICCON_PT_vuur_fluid, COMICCON_PT_vuur_flow, COMICCON_PT_vuur_domain, COMICCON_PT_vuur_wind,
          COMICCON_PT_vuur_materiaal)
PROPS = (("cc_vuur", CC_Vuur),)
