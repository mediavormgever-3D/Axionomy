# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 3, Film: je naam als filmtitel. Licht, mist en een bewegende camera bepalen de sfeer.

- Genre zet in één keer licht, kleuren, materiaal en effecten (vonken of sterretjes, een flikkerlamp).
- De camera hangt aan een rig (Empty) en kijkt met Track To naar de naam; de beweging zijn keyframes.
- Mist is een Volume Scatter in de World: daardoor zie je de lichtbundels van de Spot-lampen.
- Scherptediepte (Depth of Field) maakt de achtergrond wazig, zoals bij een echte filmcamera.
"""

import math

import bmesh
import bpy

from .. import instellingen as inst, materialen, naam as naammod
from ..materialen import kleur4, zet
from ..stappen import Stap
from . import basis

ID = "film"
NUMMER = 3
TITEL = "Film"
UITLEG = "Licht en camera: je naam als filmtitel"
EIND = 84            # 3,5 seconde
PIEK = 64
VIDEO = True
PIN = "licht"
TABS = {'SCENE', 'WORLD', 'DATA', 'RENDER'}
EERSTE_TAB = 'SCENE'
NAAM_Z = 1.25

GENRES = {
    # wereld, mist, hoofdlicht, randlicht, naam (kleur, metallic, roughness), vonken, tagline
    "SCIFI": dict(wereld=(0.0, 0.006, 0.02), mist=0.5, licht=(0.45, 0.8, 1.0), sterkte=2500, rand=(0.15, 0.45, 1.0),
                  naam=((0.55, 0.75, 1.0), 0.5, 0.25), vonken=None, vloer=(0.0, 0.9, 1.0),
                  tagline="BINNENKORT IN EEN MELKWEG BIJ JOU IN DE BUURT"),
    "HORROR": dict(wereld=(0.008, 0.0, 0.0), mist=0.8, licht=(1.0, 0.12, 0.05), sterkte=1800, rand=(0.55, 0.65, 1.0),
                   naam=((0.32, 0.02, 0.02), 0.0, 0.55), vonken=None, vloer=None,
                   tagline="NA DEZE FILM DURF JE NOOIT MEER TE RENDEREN"),
    "FANTASY": dict(wereld=(0.012, 0.006, 0.025), mist=0.55, licht=(1.0, 0.78, 0.42), sterkte=2200, rand=(0.7, 0.35, 1.0),
                    naam=((1.0, 0.7, 0.25), 0.6, 0.25), vonken=(1.0, 0.85, 0.4), vloer=None,
                    tagline="EEN LEGENDE WORDT GEBOREN"),
    "ACTIE": dict(wereld=(0.02, 0.008, 0.0), mist=0.4, licht=(1.0, 0.5, 0.15), sterkte=2600, rand=(1.0, 0.95, 0.9),
                  naam=((0.7, 0.72, 0.75), 0.4, 0.35), vonken=(1.0, 0.35, 0.05), vloer=None,
                  tagline="DEZE ZOMER. GEEN GENADE."),
}
GENRE_ITEMS = [
    ("SCIFI", "Sci-fi", "Ruimte, blauw licht en een gloeiende vloer", 'WORLD', 0),
    ("HORROR", "Horror", "Rood licht van onderen, veel mist, een flikkerende lamp", 'GHOST_ENABLED', 1),
    ("FANTASY", "Fantasy", "Goud, paars en zwevende sterretjes", 'SHADERFX', 2),
    ("ACTIE", "Actie", "Staal, oranje licht en vonken", 'FORCE_FORCE', 3),
]
CAMERA_ITEMS = [
    ("DOLLY", "Inzoomen", "De camera rijdt langzaam op je naam af", 'VIEW_ZOOM', 0),
    ("ORBIT", "Rondje", "De camera draait om je naam heen", 'ORIENTATION_GIMBAL', 1),
    ("KRAAN", "Kraan omhoog", "De camera begint laag en gaat omhoog, zoals een kraan op een filmset", 'SORT_DESC', 2),
    ("SCHUD", "Schudden", "Een camera uit de hand: onrustig, alsof er iets gebeurt", 'FORCE_TURBULENCE', 3),
]


def instellingen(sc):
    return sc.cc_film


def _o(sc, naam):
    for o in sc.objects:
        if o.name.split(".")[0] == naam:
            return o
    return None


def pin_object(sc):
    return _o(sc, "Key Light")


# --- reageren op de knoppen ----------------------------------------------------------------

def _bij_genre(self, context):
    sc = self.id_data
    gd = GENRES[self.genre]
    self["lichtkleur"] = gd["licht"]
    self["lichtsterkte"] = gd["sterkte"]
    self["mist"] = gd["mist"]
    basis.wereldkleur(sc, gd["wereld"], 1.0)
    _mist(self)
    _licht(self)
    rand = _o(sc, "Rim Light")
    if rand is not None:
        rand.data.color = gd["rand"]
    kleur, metaal, ruw = gd["naam"]
    mat = bpy.data.materials.get("Film naam")
    if mat is not None:
        b = mat.node_tree.nodes["Principled BSDF"]
        zet(b, **{"Base Color": kleur4(kleur), "Metallic": metaal, "Roughness": ruw})
    vloer = bpy.data.materials.get("Film vloer")
    if vloer is not None:
        n = vloer.node_tree.nodes
        n["Raster"].inputs["Strength"].default_value = 3.5 if gd["vloer"] else 0.0
        if gd["vloer"]:
            n["Raster"].inputs["Color"].default_value = kleur4(gd["vloer"])
    tag = _o(sc, "Tagline")
    if tag is not None:
        tag.data.body = gd["tagline"]
    _vonken(sc, gd["vonken"])
    _flikker(sc, self.genre == "HORROR")
    onder = _o(sc, "Onderlicht")
    if onder is not None:
        onder.data.energy = 500 if self.genre == "HORROR" else 0.0


def _licht(self, context=None):
    key = _o(self.id_data, "Key Light")
    if key is not None:
        key.data.color = self.lichtkleur
        key.data.energy = self.lichtsterkte


def _mist(self, context=None):
    w = self.id_data.world
    if w is None:
        return
    nodes, links = w.node_tree.nodes, w.node_tree.links
    vol = nodes.get("Mist")
    if vol is None:
        vol = nodes.new('ShaderNodeVolumeScatter')
        vol.name = "Mist"
        uit = next(n for n in nodes if n.type == 'OUTPUT_WORLD')
        links.new(vol.outputs[0], uit.inputs["Volume"])
    vol.inputs["Density"].default_value = 0.06 * self.mist
    vol.inputs["Anisotropy"].default_value = 0.6   # licht verstrooit vooral naar voren: lichtbundels


def _bij_camera(self, context):
    sc = self.id_data
    rig, cam = _o(sc, "Camera-rig"), _o(sc, "Camera")
    if rig is None or cam is None:
        return
    basis.wis_animatie(rig)
    basis.wis_animatie(cam)
    rig.rotation_euler = (0, 0, 0)
    e = EIND
    if self.camera == "DOLLY":
        basis.keyframes(cam, "location", [(1, (0, -15.0, 0.55)), (e, (0, -8.2, 0.15))])
    elif self.camera == "ORBIT":
        cam.location = (0, -10.0, 0.6)
        basis.keyframes(rig, "rotation_euler", [(1, (0, 0, math.radians(-38))), (e, (0, 0, math.radians(30)))])
    elif self.camera == "KRAAN":
        basis.keyframes(cam, "location", [(1, (0, -9.5, -1.0)), (e, (0, -9.0, 3.8))])
    else:  # SCHUD
        basis.keyframes(cam, "location", [(1, (0, -9.0, 0.4)), (e, (0, -8.6, 0.35))])
        for fc in basis._fcurves(cam):
            if fc.data_path == "location" and fc.array_index in (0, 2):
                ruis = fc.modifiers.new('NOISE')
                ruis.scale = 6.0
                ruis.strength = 0.25
                ruis.phase = 3.0 + fc.array_index
    _scherpte(self)


def _scherpte(self, context=None):
    cam = _o(self.id_data, "Camera")
    if cam is None:
        return
    cam.data.dof.use_dof = self.scherpte < 16.0
    cam.data.dof.aperture_fstop = self.scherpte


def _vonken(sc, kleur):
    bron = _o(sc, "Vonken")
    if bron is None:
        return
    mod = bron.modifiers.get("Vonken")
    aan = kleur is not None
    mod.show_render = aan
    mod.show_viewport = aan
    if aan:
        mat = bpy.data.materials.get("Film vonk")
        mat.node_tree.nodes["Emission"].inputs["Color"].default_value = kleur4(kleur)


def _flikker(sc, aan):
    key = _o(sc, "Key Light")
    if key is None:
        return
    basis.wis_animatie(key.data)
    if aan:
        basis.keyframes(key.data, "energy", [(1, key.data.energy), (EIND, key.data.energy)])
        for fc in basis._fcurves(key.data):
            ruis = fc.modifiers.new('NOISE')
            ruis.scale = 2.0
            ruis.strength = key.data.energy * 1.3
            ruis.blend_type = 'ADD'


def _bij_lichtkleur(self, context):
    _licht(self)
    if self.genre == "HORROR":
        _flikker(self.id_data, True)


class CC_Film(bpy.types.PropertyGroup):
    naam_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    genre: bpy.props.EnumProperty(name="Genre", items=GENRE_ITEMS, default="SCIFI", update=_bij_genre)
    camera: bpy.props.EnumProperty(name="Camerabeweging", items=CAMERA_ITEMS, default="DOLLY", update=_bij_camera)
    scherpte: bpy.props.FloatProperty(name="F-Stop", description="Klein getal = achtergrond wazig, zoals in een film. 16 = alles scherp",
                                      default=2.8, min=1.0, max=16.0, step=10, precision=1, update=_scherpte)
    lichtkleur: bpy.props.FloatVectorProperty(name="Color", subtype='COLOR', size=3, min=0, max=1,
                                              default=GENRES["SCIFI"]["licht"], update=_bij_lichtkleur)
    lichtsterkte: bpy.props.FloatProperty(name="Power", description="Hoe fel de lamp is, in watt", subtype='POWER',
                                          default=GENRES["SCIFI"]["sterkte"], min=0.0, max=8000.0, step=1000, precision=0,
                                          update=_bij_lichtkleur)
    mist: bpy.props.FloatProperty(name="Density", description="Hoeveel mist. Met mist zie je de lichtbundels",
                                  default=GENRES["SCIFI"]["mist"], min=0.0, max=1.0, step=5, precision=2,
                                  subtype='FACTOR', update=_mist)


# --- bouwen --------------------------------------------------------------------------------

def _vloer_materiaal():
    mat, b = materialen.principled("Film vloer", **{"Base Color": (0.02, 0.02, 0.025, 1), "Roughness": 0.18,
                                                    "Metallic": 0.0})
    n, l = mat.node_tree.nodes, mat.node_tree.links
    co = n.new('ShaderNodeTexCoord')
    schaal = n.new('ShaderNodeVectorMath')
    schaal.operation = 'SCALE'
    schaal.inputs["Scale"].default_value = 1.0
    l.new(co.outputs["Object"], schaal.inputs[0])
    frac = n.new('ShaderNodeVectorMath')
    frac.operation = 'FRACTION'
    l.new(schaal.outputs[0], frac.inputs[0])
    xyz = n.new('ShaderNodeSeparateXYZ')
    l.new(frac.outputs[0], xyz.inputs[0])
    lijnen = []
    for as_ in ("X", "Y"):
        m = n.new('ShaderNodeMath')
        m.operation = 'LESS_THAN'
        m.inputs[1].default_value = 0.035
        l.new(xyz.outputs[as_], m.inputs[0])
        lijnen.append(m)
    of = n.new('ShaderNodeMath')
    of.operation = 'MAXIMUM'
    l.new(lijnen[0].outputs[0], of.inputs[0])
    l.new(lijnen[1].outputs[0], of.inputs[1])
    raster = n.new('ShaderNodeEmission')
    raster.name = "Raster"
    zet(raster, Color=(0, 0.9, 1, 1), Strength=0.0)
    mix = n.new('ShaderNodeMixShader')
    l.new(of.outputs[0], mix.inputs[0])
    l.new(b.outputs[0], mix.inputs[1])
    l.new(raster.outputs[0], mix.inputs[2])
    uit = next(x for x in n if x.type == 'OUTPUT_MATERIAL')
    l.new(mix.outputs[0], uit.inputs["Surface"])
    return mat


def _tekst(sc, tekst, objnaam, grootte, z, mat):
    t = naammod.tekst_object(sc, tekst, objnaam, "Anton-Regular.ttf", extrude=0.0, spatiering=1.25)
    t.data.size = grootte
    t.location = (0, -0.4, z)
    t.rotation_euler = (math.radians(90), 0, 0)
    t.data.materials.append(mat)
    return t


def bouw(naam):
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, look='AgX - High Contrast')
    sc["cc_id"] = ID
    g = instellingen(sc)
    sc.eevee.use_raytracing = True
    sc.eevee.volumetric_tile_size = '8'
    sc.eevee.volumetric_samples = 48
    sc.eevee.volumetric_end = 60.0
    sc.eevee.use_volumetric_shadows = True
    basis.wereldkleur(sc, GENRES["SCIFI"]["wereld"], 1.0)

    obj = naammod.naam_mesh(sc, naam.upper(), f"{naam} (film)", "Anton-Regular.ttf", breedte=5.2, hoogte=1.7,
                            extrude=0.09, bevel=0.012, spatiering=1.1)
    obj.location = (0, 0, NAAM_Z)
    materialen.principled("Film naam", **{"Roughness": 0.2, "Metallic": 1.0})
    obj.data.materials.append(bpy.data.materials["Film naam"])
    g.naam_obj = obj

    tekstmat = materialen.emissie("Film tekst", (0.85, 0.85, 0.9), 1.5)
    _tekst(sc, inst.PRESENTEERT, "Presenteert", 0.2, NAAM_Z + 1.2, tekstmat)
    _tekst(sc, GENRES["SCIFI"]["tagline"], "Tagline", 0.19, NAAM_Z - 1.18, tekstmat)

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40)
    vloer = basis.mesh_object(sc, "Vloer", bm)
    vloer.data.materials.append(_vloer_materiaal())

    doel = basis.doel(sc, "Kijkpunt", (0, 0, NAAM_Z - 0.1))
    rig = bpy.data.objects.new("Camera-rig", None)
    rig.location = (0, 0, NAAM_Z)
    sc.collection.objects.link(rig)
    cam = basis.camera(sc, "Camera", (0, -9.0, 0.3), doel, lens=40)
    cam.parent = rig
    cam.data.dof.focus_object = doel
    cam.data.sensor_width = 36

    key = basis.lamp(sc, "Key Light", 'SPOT', (-2.2, -6.0, 3.8), 2500, GENRES["SCIFI"]["licht"], doel, grootte=0.25)
    key.data.spot_size = math.radians(48)
    key.data.spot_blend = 0.35
    rand = basis.lamp(sc, "Rim Light", 'SPOT', (1.8, 4.5, 4.0), 4500, GENRES["SCIFI"]["rand"], doel, grootte=0.2)
    rand.data.spot_size = math.radians(40)
    rand.data.spot_blend = 0.4
    onder = basis.lamp(sc, "Onderlicht", 'POINT', (0, -1.6, 0.1), 0.0, (1.0, 0.08, 0.02), None, grootte=0.3)

    # Vonken of sterretjes die opstijgen (Fantasy, Actie).
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=4.0)
    bron = basis.mesh_object(sc, "Vonken", bm)
    bron.location = (0, 0.3, 0.02)
    bron.show_instancer_for_render = False
    bron.show_instancer_for_viewport = False
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.5)
    vonk = basis.mesh_object(sc, "Vonk", bm)
    vonk.data.materials.append(materialen.emissie("Film vonk", (1.0, 0.8, 0.4), 18.0))
    vonk.location = (0, 40, -40)
    vonk.hide_render = True
    vonk.hide_viewport = True
    ps = bron.modifiers.new("Vonken", 'PARTICLE_SYSTEM')
    p = ps.particle_system.settings
    p.name = "Vonken"
    p.count = 260
    p.frame_start = 1
    p.frame_end = EIND
    p.lifetime = 90
    p.lifetime_random = 0.5
    p.normal_factor = 0.6
    p.factor_random = 0.4
    p.effector_weights.gravity = -0.08
    p.brownian_factor = 0.8
    p.drag_factor = 0.3
    p.render_type = 'OBJECT'
    p.instance_object = vonk
    p.particle_size = 0.022
    p.size_random = 0.6
    p.display_method = 'RENDER'
    ps.particle_system.point_cache.frame_end = EIND

    g.camera = "DOLLY"
    g.genre = "SCIFI"
    _bij_camera(g, None)
    return sc


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("Je naam wordt een filmtitel. Kies een genre: Sci-fi, Horror, Fantasy of Actie.",
         lambda v: v.veranderd("genre"),
         blender="een genre is hier een set lampen, kleuren en materialen tegelijk. Op een filmset doet een hele ploeg dit.",
         markeer={"genre"}, tab='SCENE'),
    Stap("Kies hoe de camera beweegt en druk onderin op ▶.",
         lambda v: v.veranderd("camera") and v.afgespeeld(20),
         blender="de camera hangt aan een rig en kijkt met de constraint Track To steeds naar je naam.",
         markeer={"camera", "play"}, tab='SCENE'),
    Stap("Licht maakt de sfeer. Geef de Key Light een andere kleur of sterkte (Power).",
         lambda v: v.veranderd("lichtkleur", "lichtsterkte"),
         blender="de Key Light is de hoofdlamp. De Rim Light erachter geeft je naam een lichte rand.",
         markeer={"lichtkleur", "lichtsterkte"}, tab='DATA'),
    Stap("Zet de mist hoger of lager (Density). Zie je de lichtbundels?",
         lambda v: v.veranderd("mist"),
         blender="mist is een Volume Scatter in de World. Licht dat erdoor gaat, wordt zichtbaar.",
         markeer={"mist"}, tab='WORLD'),
    Stap("Render je trailer: druk rechtsboven op Render.",
         lambda v: v.gerenderd,
         blender="een film van twee uur heeft zo'n 170.000 frames. Elk frame wordt zo gerenderd.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Gelukt! Je trailer staat in de map Comic Con. Alle drie de scènes gedaan: dat is echt Blender-werk."


# --- panels --------------------------------------------------------------------------------

def _hier(context):
    return context.scene.get("cc_id") == ID


def _markeer(context):
    from ..kern import gemarkeerd
    return gemarkeerd(context)


def _uitleg(layout, regels):
    kol = layout.column(align=True)
    kol.scale_y = 0.75
    kol.enabled = False
    for r in regels:
        kol.label(text=r)


class _Basis:
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'

    @classmethod
    def poll(cls, context):
        return _hier(context)


class COMICCON_PT_film_genre(_Basis, bpy.types.Panel):
    bl_context = "scene"
    bl_label = "Genre"

    def draw(self, context):
        g, m = instellingen(context.scene), _markeer(context)
        kol = self.layout.column()
        kol.alert = "genre" in m
        kol.scale_y = 1.25
        kol.prop(g, "genre", expand=True)


class COMICCON_PT_film_camera(_Basis, bpy.types.Panel):
    bl_context = "scene"
    bl_label = "Camera"

    def draw_header(self, context):
        self.layout.label(text="", icon='CAMERA_DATA')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "camera" in m
        kol.scale_y = 1.15
        kol.prop(g, "camera", expand=True)
        layout.separator()
        layout.label(text="Depth of Field")
        layout.prop(g, "scherpte", slider=True)
        _uitleg(layout, ["Laag = achtergrond wazig."])


class COMICCON_PT_film_licht(_Basis, bpy.types.Panel):
    bl_context = "data"
    bl_label = "Light"

    def draw_header(self, context):
        self.layout.label(text="", icon='LIGHT_SPOT')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        layout.label(text="Key Light (de hoofdlamp)")
        rij = layout.row()
        rij.alert = "lichtkleur" in m
        rij.scale_y = 1.3
        rij.prop(g, "lichtkleur")
        rij = layout.row()
        rij.alert = "lichtsterkte" in m
        rij.prop(g, "lichtsterkte", slider=True)
        _uitleg(layout, ["Klik op de kleur om een andere te kiezen."])


class COMICCON_PT_film_mist(_Basis, bpy.types.Panel):
    bl_context = "world"
    bl_label = "Volume"

    def draw_header(self, context):
        self.layout.label(text="", icon='OUTLINER_DATA_VOLUME')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        layout.label(text="Volume Scatter (mist)")
        rij = layout.row()
        rij.alert = "mist" in m
        rij.scale_y = 1.3
        rij.prop(g, "mist", slider=True)
        _uitleg(layout, ["0 = helder, 1 = dikke mist."])


PANELS = (COMICCON_PT_film_genre, COMICCON_PT_film_camera, COMICCON_PT_film_licht, COMICCON_PT_film_mist)
PROPS = (("cc_film", CC_Film),)
