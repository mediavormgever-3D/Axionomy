# SPDX-License-Identifier: GPL-3.0-or-later
"""Scène 2, Comic: je naam als stripplaatje. Toon shading, een zwarte lijn (Solidify) en een POW!

Alles in de echte Blender-manier, alleen met minder knoppen:
- toon shading: Diffuse BSDF ▸ Shader to RGB ▸ Color Ramp (constant), zodat licht en schaduw vlakke kleuren worden;
- de zwarte lijn: Solidify-modifier met Flip Normals en een zwart materiaal met Backface Culling
  (de "inverted hull"-truc uit games);
- de achtergrond: stralen en rasterpuntjes, alleen met nodes;
- de camera is orthografisch: geen perspectief, plat als een tekening.
"""

import math

import bmesh
import bpy

from .. import materialen, naam as naammod
from ..materialen import kleur4, zet
from ..stappen import Stap
from . import basis

ID = "comic"
NUMMER = 2
TITEL = "Comic"
UITLEG = "Shading: je naam als stripplaatje"
EIND = 36
PIEK = 36            # het plaatje is het laatste frame: alles staat dan stil
VIDEO = False
PIN = "naam"
TABS = {'MATERIAL', 'MODIFIER', 'DATA', 'RENDER'}
EERSTE_TAB = 'MATERIAL'
BREEDTE = 7.2        # orthografische camera: zoveel Blender-eenheden breed

STIJLEN = {
    # naam, ster, stralen 1, stralen 2, puntjes, geluid
    "HELD": ((1.0, 0.82, 0.08), (0.92, 0.12, 0.10), (0.05, 0.30, 0.85), (0.03, 0.20, 0.62), (0.35, 0.62, 1.0), (1.0, 1.0, 1.0)),
    "SCHURK": ((0.55, 1.0, 0.18), (0.42, 0.08, 0.62), (0.16, 0.04, 0.24), (0.28, 0.07, 0.38), (0.62, 0.22, 0.85), (1.0, 0.55, 0.05)),
    "RETRO": ((0.92, 0.14, 0.14), (1.0, 0.93, 0.74), (0.96, 0.72, 0.42), (1.0, 0.84, 0.58), (0.92, 0.46, 0.28), (0.05, 0.55, 0.58)),
    "MANGA": ((1.0, 1.0, 1.0), (0.82, 0.82, 0.82), (0.10, 0.10, 0.10), (0.24, 0.24, 0.24), (0.62, 0.62, 0.62), (1.0, 1.0, 1.0)),
}
STIJL_ITEMS = [
    ("HELD", "Held", "Geel, rood en blauw: een superheld", 'SOLO_ON', 0),
    ("SCHURK", "Schurk", "Paars en giftig groen", 'GHOST_ENABLED', 1),
    ("RETRO", "Retro", "Oude strip uit de jaren vijftig", 'FILE_IMAGE', 2),
    ("MANGA", "Manga", "Zwart-wit, zoals Japanse strips", 'IMAGE_ALPHA', 3),
]
GELUIDEN = ["POW!", "BAM!", "ZAP!", "WOW!", "BOEM!", "KAPOW!", "YES!"]
ONDERSCHRIFTEN = ["ONDERTUSSEN, OP COMIC CON...", "EEN HELD IS GEBOREN!", "NIEMAND ZAG DIT AANKOMEN...",
                  "WORDT VERVOLGD...", "DE WERELD IS GERED!"]


def instellingen(sc):
    return sc.cc_comic


def _obj(sc, naam):
    return sc.objects.get(naam) or bpy.data.objects.get(naam)


def _objecten(sc):
    g = instellingen(sc)
    return g.naam_obj, g.ster_obj, g.geluid_obj


# --- reageren op de knoppen ----------------------------------------------------------------

def _bij_stijl(self, context):
    naam, ster, stralen1, stralen2, puntjes, geluid = STIJLEN[self.stijl]
    self["kleur"] = naam           # zonder update: _kleuren hieronder doet alles in één keer
    _kleuren(self)


def _kleuren(self, context=None):
    sc = self.id_data
    _, ster, stralen1, stralen2, puntjes, geluid = STIJLEN[self.stijl]
    _zet_kleur("Comic naam", self.kleur)
    _zet_kleur("Comic ster", ster)
    _zet_kleur("Comic geluid", geluid)
    mat = bpy.data.materials.get("Comic achtergrond")
    if mat is not None:
        n = mat.node_tree.nodes
        n["Stralen"].inputs[6].default_value = kleur4(stralen1)
        n["Stralen"].inputs[7].default_value = kleur4(stralen2)
        n["Puntjes"].inputs[7].default_value = kleur4(puntjes)


def _zet_kleur(matnaam, kleur):
    mat = bpy.data.materials.get(matnaam)
    if mat is not None:
        mat.node_tree.nodes["Kleur"].outputs[0].default_value = kleur4(kleur)


def _bij_lijn(self, context):
    for obj in _objecten(self.id_data):
        if obj is not None and "Solidify" in obj.modifiers:
            obj.modifiers["Solidify"].thickness = self.lijn * (0.7 if obj.type == 'FONT' else 1.0)


def geluid_grootte(woord):
    """Een lang woord (KAPOW!) kleiner, zodat het binnen het plaatje blijft."""
    return min(0.95, 2.3 / (0.56 * max(len(woord), 1)))


def _bij_tekst(self, context):
    g = self
    if g.geluid_obj is not None:
        g.geluid_obj.data.body = g.effect
        g.geluid_obj.data.size = geluid_grootte(g.effect)
    o = g.onderschrift_obj
    if o is not None:
        o.data.body = g.onderschrift


def _bij_licht(self, context):
    zon = _obj(self.id_data, "Comic zon")
    if zon is not None:
        zon.rotation_euler = (math.radians(55), 0, math.radians(self.licht))


class CC_Comic(bpy.types.PropertyGroup):
    naam_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    ster_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    geluid_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    onderschrift_obj: bpy.props.PointerProperty(type=bpy.types.Object)
    stijl: bpy.props.EnumProperty(name="Stijl", items=STIJL_ITEMS, default="HELD", update=_bij_stijl)
    kleur: bpy.props.FloatVectorProperty(name="Kleur naam", subtype='COLOR', size=3, min=0, max=1,
                                         default=STIJLEN["HELD"][0], update=_kleuren)
    lijn: bpy.props.FloatProperty(name="Thickness", description="Hoe dik de zwarte lijn om alles heen is",
                                  default=0.06, min=0.0, max=0.25, step=1, precision=3, update=_bij_lijn)
    effect: bpy.props.EnumProperty(name="Geluid", items=[(t, t, "") for t in GELUIDEN], default="POW!",
                                   update=_bij_tekst)
    onderschrift: bpy.props.EnumProperty(name="Tekstvak", items=[(t, t.capitalize(), "") for t in ONDERSCHRIFTEN],
                                         default=ONDERSCHRIFTEN[0], update=_bij_tekst)
    licht: bpy.props.FloatProperty(name="Licht", description="Waar de zon vandaan komt: daar valt de schaduw van af",
                                   default=-35.0, min=-90.0, max=90.0, step=500, precision=0, subtype='NONE',
                                   update=_bij_licht)


# --- materialen ----------------------------------------------------------------------------

def toon(naam, kleur):
    """Toon shading: het licht van de zon wordt drie vlakke tinten (schaduw, licht, glans)."""
    mat, uit = materialen.nieuw(naam)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    diffuus = n.new('ShaderNodeBsdfDiffuse')
    diffuus.location = (-900, 0)
    naar_rgb = n.new('ShaderNodeShaderToRGB')
    naar_rgb.location = (-700, 0)
    r = n.new('ShaderNodeValToRGB')
    r.location = (-500, 0)
    r.color_ramp.interpolation = 'CONSTANT'
    el = r.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.42, 0.42, 0.48, 1)
    el[1].position, el[1].color = 0.12, (1.0, 1.0, 1.0, 1)
    glans = el.new(0.62)
    glans.color = (1.3, 1.3, 1.3, 1)
    basis_kleur = n.new('ShaderNodeRGB')
    basis_kleur.name = "Kleur"
    basis_kleur.label = "Kleur"
    basis_kleur.location = (-500, 250)
    basis_kleur.outputs[0].default_value = kleur4(kleur)
    keer = n.new('ShaderNodeMix')
    keer.data_type = 'RGBA'
    keer.blend_type = 'MULTIPLY'
    keer.location = (-200, 100)
    keer.inputs[0].default_value = 1.0
    em = n.new('ShaderNodeEmission')
    em.location = (100, 0)
    l.new(diffuus.outputs[0], naar_rgb.inputs[0])
    l.new(naar_rgb.outputs["Color"], r.inputs["Fac"])
    l.new(basis_kleur.outputs[0], keer.inputs[6])
    l.new(r.outputs["Color"], keer.inputs[7])
    l.new(keer.outputs[2], em.inputs["Color"])
    l.new(em.outputs[0], uit.inputs["Surface"])
    return mat


def lijn_materiaal():
    mat = materialen.emissie("Comic lijn", (0.0, 0.0, 0.0), 1.0)
    mat.use_backface_culling = True   # alleen de binnenkant van de dikke kopie is zwart te zien: een lijn
    mat.use_backface_culling_shadow = True
    return mat


def achtergrond(stijl):
    """Stralen vanuit het midden en rasterpuntjes die naar de rand groter worden. Alleen nodes."""
    _, _, s1, s2, punt, _ = STIJLEN[stijl]
    mat, uit = materialen.nieuw("Comic achtergrond")
    n, l = mat.node_tree.nodes, mat.node_tree.links
    co = n.new('ShaderNodeTexCoord')
    xyz = n.new('ShaderNodeSeparateXYZ')
    l.new(co.outputs["Object"], xyz.inputs[0])

    hoek = n.new('ShaderNodeMath')
    hoek.operation = 'ARCTAN2'
    l.new(xyz.outputs["Z"], hoek.inputs[0])
    l.new(xyz.outputs["X"], hoek.inputs[1])
    keer = n.new('ShaderNodeMath')
    keer.operation = 'MULTIPLY'
    keer.inputs[1].default_value = 22 / (2 * math.pi)
    l.new(hoek.outputs[0], keer.inputs[0])
    frac = n.new('ShaderNodeMath')
    frac.operation = 'FRACT'
    l.new(keer.outputs[0], frac.inputs[0])
    stap_ = n.new('ShaderNodeMath')
    stap_.operation = 'GREATER_THAN'
    stap_.inputs[1].default_value = 0.5
    l.new(frac.outputs[0], stap_.inputs[0])
    stralen = n.new('ShaderNodeMix')
    stralen.name = "Stralen"
    stralen.data_type = 'RGBA'
    stralen.inputs[6].default_value = kleur4(s1)
    stralen.inputs[7].default_value = kleur4(s2)
    l.new(stap_.outputs[0], stralen.inputs[0])

    # Rasterpuntjes: afstand tot het midden van elk hokje, kleiner dan een straal die naar buiten groeit.
    schaal = n.new('ShaderNodeVectorMath')
    schaal.operation = 'SCALE'
    schaal.inputs["Scale"].default_value = 9.0
    l.new(co.outputs["Object"], schaal.inputs[0])
    vfrac = n.new('ShaderNodeVectorMath')
    vfrac.operation = 'FRACTION'
    l.new(schaal.outputs[0], vfrac.inputs[0])
    min_ = n.new('ShaderNodeVectorMath')
    min_.operation = 'SUBTRACT'
    min_.inputs[1].default_value = (0.5, 0.5, 0.5)
    l.new(vfrac.outputs[0], min_.inputs[0])
    plat = n.new('ShaderNodeVectorMath')
    plat.operation = 'MULTIPLY'
    plat.inputs[1].default_value = (1.0, 0.0, 1.0)
    l.new(min_.outputs[0], plat.inputs[0])
    lengte = n.new('ShaderNodeVectorMath')
    lengte.operation = 'LENGTH'
    l.new(plat.outputs[0], lengte.inputs[0])
    afstand = n.new('ShaderNodeVectorMath')
    afstand.operation = 'LENGTH'
    l.new(co.outputs["Object"], afstand.inputs[0])
    straal = n.new('ShaderNodeMapRange')
    zet(straal, **{"From Min": 1.5, "From Max": 5.0, "To Min": 0.0, "To Max": 0.42})
    l.new(afstand.outputs["Value"], straal.inputs["Value"])
    kleiner = n.new('ShaderNodeMath')
    kleiner.operation = 'LESS_THAN'
    l.new(lengte.outputs["Value"], kleiner.inputs[0])
    l.new(straal.outputs["Result"], kleiner.inputs[1])
    puntjes = n.new('ShaderNodeMix')
    puntjes.name = "Puntjes"
    puntjes.data_type = 'RGBA'
    puntjes.inputs[7].default_value = kleur4(punt)
    l.new(kleiner.outputs[0], puntjes.inputs[0])
    l.new(stralen.outputs[2], puntjes.inputs[6])

    em = n.new('ShaderNodeEmission')
    l.new(puntjes.outputs[2], em.inputs["Color"])
    l.new(em.outputs[0], uit.inputs["Surface"])
    return mat


# --- bouwen --------------------------------------------------------------------------------

def _lijn(obj, dikte, lijnmat):
    obj.data.materials.append(lijnmat)
    mod = obj.modifiers.new("Solidify", 'SOLIDIFY')
    mod.thickness = dikte
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = 1
    mod.use_quality_normals = True
    return mod


def _ster(sc, punten=14, buiten=2.75, binnen=1.85, hoogte_factor=0.62, dikte=0.05):
    bm = bmesh.new()
    verts = []
    for i in range(punten * 2):
        a = math.pi * i / punten
        r = (buiten * (0.86 + 0.28 * ((i * 7919) % 13) / 13)) if i % 2 == 0 else binnen
        verts.append(bm.verts.new((math.cos(a) * r, 0.0, math.sin(a) * r * hoogte_factor)))
    vlak = bm.faces.new(verts)
    uit = bmesh.ops.extrude_face_region(bm, geom=[vlak])
    nieuw = [e for e in uit["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=nieuw, vec=(0, dikte, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return basis.mesh_object(sc, "Comic ster", bm)


def _rechthoek(sc, naam, x0, z0, x1, z1, y, mat):
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))]
    bm.faces.new(v)
    obj = basis.mesh_object(sc, naam, bm)
    obj.data.materials.append(mat)
    return obj


def bouw(naam):
    sc = basis.nieuwe_scene(f"{NUMMER} {TITEL}", EIND, view_transform='Standard')
    sc["cc_id"] = ID
    g = instellingen(sc)
    basis.wereldkleur(sc, (0.0, 0.0, 0.0), 0.0)
    held = STIJLEN["HELD"]
    lijnmat = lijn_materiaal()

    obj = naammod.naam_mesh(sc, naam, f"{naam} (strip)", "LuckiestGuy-Regular.ttf", breedte=5.4, hoogte=1.45,
                            extrude=0.11, bevel=0.012, spatiering=1.02)
    obj.data.materials.append(toon("Comic naam", held[0]))
    _lijn(obj, 0.06, lijnmat)
    obj.location = (0, -0.4, -0.15)
    obj.rotation_euler = (math.radians(10), 0, math.radians(-9))
    g.naam_obj = obj

    ster = _ster(sc)
    ster.data.materials.append(toon("Comic ster", held[1]))
    _lijn(ster, 0.06, lijnmat)
    ster.location = (0.15, 0.4, -0.05)
    g.ster_obj = ster

    geluid = naammod.tekst_object(sc, "POW!", "Geluid", "LuckiestGuy-Regular.ttf", extrude=0.06, bevel=0.01)
    geluid.data.size = geluid_grootte("POW!")
    geluid.data.materials.append(toon("Comic geluid", held[5]))
    _lijn(geluid, 0.04, lijnmat)
    geluid.location = (2.2, -0.6, 1.3)
    geluid.rotation_euler = (math.radians(90), math.radians(-14), 0)
    g.geluid_obj = geluid

    vak_mat = materialen.emissie("Comic tekstvak", (1.0, 0.95, 0.72), 1.0)
    vak = _rechthoek(sc, "Tekstvak", -3.38, 1.38, -0.55, 1.84, -0.9, vak_mat)
    bm = bmesh.new()  # zwart randje om het tekstvak
    for (x0, z0, x1, z1) in ((-3.42, 1.34, -0.51, 1.38), (-3.42, 1.84, -0.51, 1.88), (-3.42, 1.34, -3.38, 1.88),
                             (-0.55, 1.34, -0.51, 1.88)):
        v = [bm.verts.new(p) for p in ((x0, -0.92, z0), (x1, -0.92, z0), (x1, -0.92, z1), (x0, -0.92, z1))]
        bm.faces.new(v)
    rand = basis.mesh_object(sc, "Tekstvak rand", bm)
    rand.data.materials.append(materialen.emissie("Comic zwart", (0, 0, 0)))
    onder = naammod.tekst_object(sc, ONDERSCHRIFTEN[0], "Tekstvak tekst", "LuckiestGuy-Regular.ttf", extrude=0.0)
    onder.data.size = 0.2
    onder.data.align_x = 'LEFT'
    onder.data.materials.append(materialen.emissie("Comic tekst", (0.05, 0.05, 0.05)))
    onder.location = (-3.25, -0.95, 1.6)
    onder.rotation_euler = (math.radians(90), 0, 0)
    g.onderschrift_obj = onder

    _rechthoek(sc, "Achtergrond", -12, -7, 12, 7, 2.5, achtergrond("HELD"))

    # Het kader van het stripplaatje: vier zwarte balken vlak voor de camera.
    hoogte = BREEDTE * 9 / 16
    b, d = BREEDTE / 2, 0.11
    kader = bmesh.new()
    for (x0, z0, x1, z1) in ((-b, hoogte / 2 - d, b, hoogte / 2), (-b, -hoogte / 2, b, -hoogte / 2 + d),
                             (-b, -hoogte / 2, -b + d, hoogte / 2), (b - d, -hoogte / 2, b, hoogte / 2)):
        v = [kader.verts.new(p) for p in ((x0, -3, z0), (x1, -3, z0), (x1, -3, z1), (x0, -3, z1))]
        kader.faces.new(v)
    k = basis.mesh_object(sc, "Kader", kader)
    k.data.materials.append(bpy.data.materials["Comic zwart"])

    cam = basis.camera(sc, "Camera", (0, -10, 0))
    cam.rotation_euler = (math.radians(90), 0, 0)
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = BREEDTE
    zon = basis.lamp(sc, "Comic zon", 'SUN', (0, -4, 4), 3.0)
    zon.data.angle = 0.0
    zon.data.use_shadow = False   # strips hebben zelden slagschaduw; zonder schaduw blijven de vlakken egaal
    g.licht = -35.0
    _bij_licht(g, None)

    _animatie(sc, obj, ster, geluid)
    g.stijl = "HELD"
    return sc


def _animatie(sc, naam, ster, geluid):
    """Alles knalt in beeld: de ster draait open, de naam springt op (squash & stretch), dan het geluid."""
    basis.keyframes(ster, "scale", [(1, (0.0, 0.0, 0.0)), (9, (1.12, 1.12, 1.12)), (13, (1.0, 1.0, 1.0))])
    basis.keyframes(ster, "rotation_euler", [(1, (0, math.radians(-50), 0)), (13, (0, 0, 0))])
    basis.keyframes(naam, "scale", [(1, (0.0, 0.0, 0.0)), (5, (0.0, 0.0, 0.0)), (12, (1.18, 1.0, 0.82)),
                                    (16, (0.92, 1.0, 1.1)), (20, (1.0, 1.0, 1.0))])
    basis.keyframes(geluid, "scale", [(1, (0.0, 0.0, 0.0)), (15, (0.0, 0.0, 0.0)), (20, (1.6, 1.6, 1.6)),
                                      (25, (1.0, 1.0, 1.0))])


def pin_object(sc):
    return instellingen(sc).naam_obj


# --- begeleiding ---------------------------------------------------------------------------

STAPPEN = [
    Stap("In een strip heeft alles platte kleuren en een dikke zwarte lijn. Kies een stijl: Held, Schurk, Retro of Manga.",
         lambda v: v.veranderd("stijl", "kleur"),
         blender="dit heet toon shading. Blender maakt van licht en schaduw een paar vlakke kleuren.",
         markeer={"stijl"}, tab='MATERIAL'),
    Stap("Maak de zwarte lijn om alles dikker of dunner met Thickness.",
         lambda v: v.veranderd("lijn"),
         blender="die lijn is de Solidify-modifier: een iets dikkere kopie van je naam, binnenstebuiten en zwart.",
         markeer={"lijn"}, tab='MODIFIER'),
    Stap("Kies een geluid voor je plaatje, en een tekstje voor het vak linksboven.",
         lambda v: v.veranderd("effect", "onderschrift"),
         blender="tekst in 3D is een Text-object, net als je naam. Die kun je later nog veranderen.",
         markeer={"effect", "onderschrift"}, tab='DATA'),
    Stap("Druk onderin op ▶ en kijk hoe alles in beeld knalt.",
         lambda v: v.afgespeeld(20),
         blender="elke beweging bestaat uit keyframes. Jij zet het begin en het eind; Blender maakt de rest.",
         markeer={"play"}, tab='DATA'),
    Stap("Render je stripplaatje: druk rechtsboven op Render.",
         lambda v: v.gerenderd,
         blender="de camera is orthografisch: zonder perspectief, zo plat als een tekening.",
         markeer={"render"}, tab='RENDER'),
]
KLAAR = "Gelukt! Je stripplaatje staat in de map Comic Con. Klik bovenin op 3 Film voor de laatste scène."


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


class COMICCON_PT_comic_stijl(_Basis, bpy.types.Panel):
    bl_context = "material"
    bl_label = "Toon Shading"

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        kol = layout.column()
        kol.alert = "stijl" in m
        kol.scale_y = 1.3
        kol.prop(g, "stijl", expand=True)
        rij = layout.row()
        rij.alert = "stijl" in m
        rij.prop(g, "kleur")
        layout.prop(g, "licht", slider=True)
        _uitleg(layout, ["Licht wordt een paar vlakke tinten.", "Draai het Licht: de schaduw gaat mee."])


class COMICCON_PT_comic_lijn(_Basis, bpy.types.Panel):
    bl_context = "modifier"
    bl_label = "Solidify"

    def draw_header(self, context):
        self.layout.label(text="", icon='MOD_SOLIDIFY')

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        rij = layout.row()
        rij.alert = "lijn" in m
        rij.scale_y = 1.3
        rij.prop(g, "lijn", slider=True)
        _uitleg(layout, ["0 = geen lijn. Dik = echte stripstijl.",
                         "Flip Normals en Backface Culling", "maken van de kopie een lijn."])


class COMICCON_PT_comic_tekst(_Basis, bpy.types.Panel):
    bl_context = "data"
    bl_label = "Text"

    def draw(self, context):
        layout = self.layout
        g, m = instellingen(context.scene), _markeer(context)
        layout.label(text="Geluid")
        kol = layout.column()
        kol.alert = "effect" in m
        kol.scale_y = 1.2
        kol.prop(g, "effect", expand=True)
        layout.separator()
        layout.label(text="Tekstvak")
        rij = layout.row()
        rij.alert = "onderschrift" in m
        rij.prop(g, "onderschrift", text="")


PANELS = (COMICCON_PT_comic_stijl, COMICCON_PT_comic_lijn, COMICCON_PT_comic_tekst)
PROPS = (("cc_comic", CC_Comic),)
