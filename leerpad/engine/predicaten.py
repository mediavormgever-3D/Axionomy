# SPDX-License-Identifier: GPL-3.0-or-later
"""Predicaten: "is de stap gelukt?", gemeten aan de toestand en niet aan knoppen (§2.5, D-07).

Elk predicaat krijgt zijn argument uit de les en een `Omgeving` met de huidige toestand,
de toestand bij het begin van de stap, de gebeurtenissen (knoppen, undo) en een geheugen
per stap voor predicaten die iets moeten onthouden (bijv. welke stippen al bekeken zijn).
De namen en argumenten staan ook in schema.py; een test bewaakt dat ze gelijk blijven.
"""

import math
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Quaternion, Vector

AS = {"X": Vector((1.0, 0.0, 0.0)), "Y": Vector((0.0, 1.0, 0.0)), "Z": Vector((0.0, 0.0, 1.0))}


@dataclass
class Kijk:
    rotatie: Quaternion
    afstand: float
    kijkpunt: Vector
    perspectief: str = 'PERSP'

    @property
    def richting(self):
        """Kijkrichting: van het oog naar het kijkpunt."""
        return self.rotatie @ Vector((0.0, 0.0, -1.0))

    @property
    def oog(self):
        return self.kijkpunt + self.rotatie @ Vector((0.0, 0.0, self.afstand))

    @classmethod
    def van(cls, rv3d):
        return cls(rv3d.view_rotation.copy(), rv3d.view_distance, rv3d.view_location.copy(), rv3d.view_perspective)


@dataclass
class Omgeving:
    kijk: Kijk = None
    start_kijk: Kijk = None
    objecten: dict = field(default_factory=dict)        # naam → bpy.types.Object
    start_plek: dict = field(default_factory=dict)      # naam → Vector bij stapbegin
    start_rotatie: dict = field(default_factory=dict)   # naam → Quaternion (wereld) bij stapbegin
    start_schaal: dict = field(default_factory=dict)    # naam → Vector bij stapbegin
    start_objecten: dict = field(default_factory=dict)  # naam → SimpleNamespace(name, type) bij stapbegin
    gebeurtenissen: set = field(default_factory=set)
    geheugen: dict = field(default_factory=dict)
    modaal: set = field(default_factory=set)            # namen van lopende modale operators
    projecteer: object = None                           # punt → (x, y) in de viewport, of None
    regiogrootte: tuple = (1, 1)
    scene: object = None                                # bpy.types.Scene (voor eigenschap en 3D Cursor)
    gereedschap: str = ""                               # actief gereedschap in Object Mode, bijv. builtin.move
    actief: str = ""                                    # naam van het actieve object
    view_layer: object = None
    space: object = None                                # SpaceView3D (bijv. shading.show_xray)
    modus: str = "OBJECT"                               # modus van het actieve object: OBJECT, EDIT, ...
    selectiemodus: tuple = (True, False, False)         # Edit Mode: (vertex, edge, face)
    start_vertices: dict = field(default_factory=dict)  # naam → [Vector] (lokaal) bij stapbegin
    start_kwast: tuple = None                           # (grootte, naam) van de sculpt-kwast bij stapbegin
    start_curve: dict = field(default_factory=dict)     # naam → [Vector] (punten van de curve) bij stapbegin
    start_mesh_aantal: dict = field(default_factory=dict)  # naam → {VERT, EDGE, FACE} bij stapbegin
    _mesh: dict = field(default_factory=dict)           # cache per meting: naam → mesh-gegevens
    properties_tab: str = ""                            # actieve tab van de Properties-editor
    stap_begin: float = 0.0                             # time.monotonic() bij stapbegin (voor bestanden)
    speelt: bool = False                                # speelt de animatie af (spatie)?
    start_nodes: dict = field(default_factory=dict)     # object → {node: {"plek": Vector, "invoer": {naam: waarde}}}
    node_beeld: tuple = None                            # (x0, y0, x1, y1) van de Shader Editor, of None
    start_node_beeld: tuple = None
    uv_beeld: tuple = None                              # zoom van de UV Editor, of None
    start_uv_beeld: tuple = None
    start_uv: dict = field(default_factory=dict)        # object → [(u, v) per loop] bij stapbegin


def operatornaam(naam):
    """'transform.translate' → 'TRANSFORM_OT_translate' (zo heten ze in window.modal_operators)."""
    if "_OT_" in naam:
        return naam
    deel, rest = naam.split(".", 1)
    return f"{deel.upper()}_OT_{rest}"


# --- Gebeurtenissen en combinaties -------------------------------------------------------

def knop(arg, omg):
    return f"knop:{arg}" in omg.gebeurtenissen


def leerpadknop_gebruikt(arg, omg):
    return f"leerpadknop:{arg}" in omg.gebeurtenissen


def ongedaan_gemaakt(arg, omg):
    return "undo" in omg.gebeurtenissen


def alle(arg, omg):
    # Bewust alle delen evalueren (geen kortsluiting): predicaten met geheugen moeten elke tik meekijken.
    uitkomsten = [evalueer(deel, omg) for deel in arg]
    return all(uitkomsten)


def een_van(arg, omg):
    uitkomsten = [evalueer(deel, omg) for deel in arg]
    return any(uitkomsten)


def niet(arg, omg):
    return not evalueer(arg, omg)


# --- Kijken --------------------------------------------------------------------------------

def kijkrichting_veranderd(arg, omg):
    hoek = omg.start_kijk.richting.angle(omg.kijk.richting, 0.0)
    return math.degrees(hoek) >= arg["minimaal"]


def kijkt_van_onder(arg, omg):
    return omg.kijk.oog.z < -arg.get("diepte", 0.5)


def kijkt_van_boven(arg, omg):
    return omg.kijk.richting.z <= -math.cos(math.radians(arg.get("marge", 20)))


def kijkt_langs_as(arg, omg):
    return abs(omg.kijk.richting.dot(AS[arg["as"]])) >= math.cos(math.radians(arg.get("marge", 20)))


def as_horizontaal(arg, omg):
    """De as loopt (bijna) recht van links naar rechts over het scherm."""
    in_beeld = omg.kijk.rotatie.inverted() @ AS[arg["as"]]
    return abs(in_beeld.x) >= math.cos(math.radians(arg.get("marge", 15)))


def perspectief(arg, omg):
    """PERSP of ORTHO (orthografisch: na een klik op de navigatie-gizmo)."""
    return omg.kijk.perspectief == arg["is"]


def afstand_veranderd(arg, omg):
    return abs(omg.kijk.afstand / omg.start_kijk.afstand - 1.0) >= arg["minimaal"]


def kijkpunt_verschoven(arg, omg):
    """Met `relatief: true` is `minimaal` een deel van de kijkafstand: ingezoomd is een meter ver."""
    minimaal = arg["minimaal"] * (omg.start_kijk.afstand if arg.get("relatief") else 1.0)
    return (omg.kijk.kijkpunt - omg.start_kijk.kijkpunt).length >= minimaal


def _dichtbij(punt, afstand, midden, omg):
    """Dichtbij en (bijna) midden in beeld.

    Gemeten aan kijkrichting en afstand, niet aan de projectie in de viewport: die werkt
    Blender pas bij met de volgende tekenbeurt, en dan telt een punt soms niet (gemeten).
    `midden` is het deel van het beeld rond het midden: 0,5 ≈ binnen 10° van de kijkrichting.
    """
    punt = Vector(punt)
    naar_punt = punt - omg.kijk.oog
    if naar_punt.length > afstand:
        return False
    if omg.kijk.perspectief == 'ORTHO':
        zijwaarts = naar_punt - naar_punt.project(omg.kijk.richting)
        return zijwaarts.length <= midden * 0.4 * omg.kijk.afstand
    if naar_punt.length < 1e-6:
        return True
    return math.degrees(omg.kijk.richting.angle(naar_punt)) <= midden * 20


def punt_dichtbij(arg, omg):
    return _dichtbij(arg["punt"], arg["afstand"], arg.get("midden", 0.5), omg)


def punten_bekeken(arg, omg):
    bekeken = omg.geheugen.setdefault("bekeken", set())
    for i, punt in enumerate(arg["punten"]):
        if i not in bekeken and _dichtbij(punt, arg["afstand"], arg.get("midden", 0.5), omg):
            bekeken.add(i)
    return len(bekeken) == len(arg["punten"])


# --- Objecten ------------------------------------------------------------------------------

def _verschil(arg, omg):
    obj = omg.objecten.get(arg["object"])
    begin = omg.start_plek.get(arg["object"])
    if obj is None or begin is None:
        return None
    return obj.location - begin


def bestaat(arg, omg):
    return arg["object"] in omg.objecten


def geselecteerd(arg, omg):
    obj = omg.objecten.get(arg["object"])
    return obj is not None and obj.select_get()


def verplaatst(arg, omg):
    verschil = _verschil(arg, omg)
    return verschil is not None and abs(verschil["XYZ".index(arg["as"])]) >= arg["minimaal"]


def niet_verplaatst(arg, omg):
    verschil = _verschil(arg, omg)
    marge = arg.get("marge", 0.05)
    return verschil is not None and all(abs(verschil["XYZ".index(a)]) <= marge for a in arg["assen"])


def verplaatst_over_assen(arg, omg):
    verschil = _verschil(arg, omg)
    per_as = arg.get("per_as", 0.1)
    return verschil is not None and sum(abs(v) >= per_as for v in verschil) >= arg["aantal"]


def verplaatst_langs_een_as(arg, omg):
    """Minstens `minimaal` langs precies één as; de andere twee (bijna) niet."""
    verschil = _verschil(arg, omg)
    if verschil is None:
        return False
    marge = arg.get("marge", 0.05)
    groot = [abs(v) >= arg["minimaal"] for v in verschil]
    klein = [abs(v) <= marge for v in verschil]
    return sum(groot) == 1 and sum(klein) == 2


def positie_bij(arg, omg):
    obj = omg.objecten.get(arg["object"])
    return obj is not None and (obj.location - Vector(arg["punt"])).length <= arg["afstand"]


def _draaiing(arg, omg):
    """(hoek in graden, as) van de draaiing sinds het stapbegin, in wereldcoördinaten."""
    obj = omg.objecten.get(arg["object"])
    begin = omg.start_rotatie.get(arg["object"])
    if obj is None or begin is None:
        return None, None
    verschil = obj.matrix_world.to_quaternion() @ begin.inverted()
    as_, hoek = verschil.to_axis_angle()
    hoek = math.degrees(hoek)
    if hoek > 180:
        hoek, as_ = 360 - hoek, -as_
    return hoek, as_


def gedraaid(arg, omg):
    """Minstens `minimaal` graden gedraaid (en hoogstens `maximaal`), eventueel rond één as."""
    hoek, as_ = _draaiing(arg, omg)
    if hoek is None or hoek < arg["minimaal"] or hoek > arg.get("maximaal", 180):
        return False
    return "as" not in arg or abs(as_.dot(AS[arg["as"]])) >= 0.97


def _verhouding(arg, omg):
    obj = omg.objecten.get(arg["object"])
    begin = omg.start_schaal.get(arg["object"])
    if obj is None or begin is None or min(abs(v) for v in begin) < 1e-6:
        return None
    return [obj.scale[i] / begin[i] for i in range(3)]


def geschaald(arg, omg):
    """Geschaald sinds het stapbegin: uniform, of langs één as (de andere blijven gelijk).

    Met `factor` moet de verhouding (bijna) precies dat zijn; anders minstens `verschil` (25%).
    """
    r = _verhouding(arg, omg)
    if r is None:
        return False
    marge = arg.get("marge", 0.03)
    if "as" in arg:
        i = "XYZ".index(arg["as"])
        if any(abs(r[j] - 1) > marge for j in range(3) if j != i):
            return False
        waarde = r[i]
    else:
        if max(r) - min(r) > marge * max(r):
            return False
        waarde = sum(r) / 3
    if "factor" in arg:
        return abs(waarde - arg["factor"]) <= marge * arg["factor"]
    return abs(waarde - 1) >= arg.get("verschil", 0.25)


def schaal_bij(arg, omg):
    obj = omg.objecten.get(arg["object"])
    marge = arg.get("marge", 0.1)
    return obj is not None and all(abs(obj.scale[i] - s) <= marge * abs(s) for i, s in enumerate(arg["schaal"]))


def wijst_naar(arg, omg):
    """De lokale as (standaard Y) van het object wijst naar `punt`, binnen `marge` graden."""
    obj = omg.objecten.get(arg["object"])
    if obj is None:
        return False
    richting = obj.matrix_world.to_3x3() @ AS[arg.get("as", "Y")]
    doel = Vector(arg["punt"]) - obj.matrix_world.translation
    if richting.length < 1e-6 or doel.length < 1e-6:
        return False
    return math.degrees(richting.angle(doel)) <= arg.get("marge", 8)


def gereedschap_actief(arg, omg):
    return omg.gereedschap == arg


def _lees_pad(pad, omg, begin=None):
    """'scene.tool_settings.transform_pivot_point' veilig uitlezen: alleen attributen, geen eval.

    Met `begin` (bijv. een object) begint het pad daar: 'location.x'.
    """
    delen = pad.split(".")
    if begin is not None:
        waarde = begin
    elif delen[0] == "scene" and omg.scene is not None:
        waarde, delen = omg.scene, delen[1:]
    elif delen[0] == "space" and omg.space is not None:
        waarde, delen = omg.space, delen[1:]
    else:
        return None
    for deel in delen:
        index = None
        if deel.endswith("]") and "[" in deel:  # bijv. transform_orientation_slots[0]
            deel, index = deel[:-1].split("[", 1)
        if deel.startswith("_") or not hasattr(waarde, deel):
            return None
        waarde = getattr(waarde, deel)
        if index is not None:
            if not index.isdigit() or int(index) >= len(waarde):
                return None
            waarde = waarde[int(index)]
    return waarde


def eigenschap(arg, omg):
    waarde = _lees_pad(arg["pad"], omg)
    if waarde is None:
        return False
    if "is" in arg and waarde != arg["is"]:
        return False
    if "groter_dan" in arg and not waarde > arg["groter_dan"]:
        return False
    if "kleiner_dan" in arg and not waarde < arg["kleiner_dan"]:
        return False
    return True


def object_eigenschap(arg, omg):
    """Een eigenschap van een object, bijv. {pad: location.x, bij: 2} of {pad: rotation_euler.z, bij: 45, graden: true}."""
    obj = omg.objecten.get(arg["object"])
    waarde = _lees_pad(arg["pad"], omg, begin=obj) if obj is not None else None
    if waarde is None:
        return False
    if arg.get("graden"):
        waarde = math.degrees(waarde)
    if "is" in arg and waarde != arg["is"]:
        return False
    if "bij" in arg and abs(waarde - arg["bij"]) > arg.get("marge", 0.001 if not arg.get("graden") else 0.1):
        return False
    if "groter_dan" in arg and not waarde > arg["groter_dan"]:
        return False
    if "kleiner_dan" in arg and not waarde < arg["kleiner_dan"]:
        return False
    return True


def actief(arg, omg):
    """Het actieve object (het laatst aangeklikte; lichtere oranje rand)."""
    return omg.actief == arg["object"]


def ouder_is(arg, omg):
    obj = omg.objecten.get(arg["object"])
    return obj is not None and obj.parent is not None and obj.parent.name == arg["ouder"]


def collectie(arg, omg):
    """Er is een collection met deze naam, met minstens zoveel objecten."""
    if omg.scene is None:
        return False
    for coll in omg.scene.collection.children_recursive:
        if coll.name == arg["naam"]:
            return len(coll.all_objects) >= arg.get("minimaal_objecten", 0)
    return False


def collectie_verborgen(arg, omg):
    """Verborgen met het oogje in de Outliner (dat hoort bij de view layer)."""
    def zoek(laag):
        for kind in laag.children:
            if kind.name == arg["naam"]:
                return kind
            gevonden = zoek(kind)
            if gevonden is not None:
                return gevonden
        return None
    laag = zoek(omg.view_layer.layer_collection) if omg.view_layer is not None else None
    return laag is not None and laag.hide_viewport


def cursor_bij(arg, omg):
    return omg.scene is not None and (omg.scene.cursor.location - Vector(arg["punt"])).length <= arg["afstand"]


def punt_van_object_bij(arg, omg):
    """Een punt van het object (in zijn eigen coördinaten) ligt op een plek in de wereld (bijv. een scharnier)."""
    obj = omg.objecten.get(arg["object"])
    if obj is None:
        return False
    return (obj.matrix_world @ Vector(arg["lokaal"]) - Vector(arg["punt"])).length <= arg["afstand"]


def verplaatst_lokaal(arg, omg):
    """Verplaatst langs de eigen (lokale) as van het object, niet schuin daarop."""
    verschil = _verschil(arg, omg)
    if verschil is None:
        return False
    obj = omg.objecten[arg["object"]]
    as_ = (obj.matrix_world.to_3x3() @ AS[arg["as"]]).normalized()
    langs = verschil.dot(as_)
    dwars = (verschil - as_ * langs).length
    return abs(langs) >= arg["minimaal"] and dwars <= arg.get("marge", 0.05)


def _past(obj, arg):
    if "soort" in arg and obj.type != arg["soort"]:
        return False
    return "naam_begint" not in arg or obj.name.startswith(arg["naam_begint"])


def aantal(arg, omg):
    n = sum(_past(obj, arg) for obj in omg.objecten.values())
    return n >= arg.get("minimaal", 0) and n <= arg.get("maximaal", 10 ** 9)


def meer_objecten(arg, omg):
    """Er zijn minstens `minimaal` objecten bijgekomen sinds het stapbegin (bijv. Shift+D)."""
    nu = sum(_past(obj, arg) for obj in omg.objecten.values())
    begin = sum(_past(obj, arg) for obj in omg.start_objecten.values())
    return nu - begin >= arg["minimaal"]


def minder_objecten(arg, omg):
    return len(omg.start_objecten) - len(omg.objecten) >= arg["minimaal"]


def hoogste_punt(arg, omg):
    """Het hoogste punt van alle zichtbare meshes (bijv. een toren van blokken)."""
    hoogste = -1e9
    for obj in omg.objecten.values():
        if obj.type == 'MESH' and not obj.hide_get():
            hoogste = max([hoogste] + [(obj.matrix_world @ Vector(hoek)).z for hoek in obj.bound_box])
    return hoogste >= arg["minimaal"]


def verborgen(arg, omg):
    obj = omg.objecten.get(arg["object"])
    return obj is not None and obj.hide_get()


# --- Edit Mode en de mesh zelf ------------------------------------------------------------

MAX_VERTICES = 50000  # grotere meshes meten we niet per tik


def mesh_gegevens(obj):
    """Vertices (lokaal), aantallen en selectie van een mesh, ook in Edit Mode.

    In Edit Mode staat de echte toestand in de bmesh van de editor, niet in obj.data.
    """
    if obj is None or obj.type != 'MESH':
        return None
    if obj.mode == 'EDIT':
        bm = bmesh.from_edit_mesh(obj.data)
        if len(bm.verts) > MAX_VERTICES:
            return None
        verts, edges, faces = bm.verts, bm.edges, bm.faces
    else:
        me = obj.data
        if len(me.vertices) > MAX_VERTICES:
            return None
        verts, edges, faces = me.vertices, me.edges, me.polygons
    return {
        "co": [v.co.copy() for v in verts],
        "aantal": {"VERT": len(verts), "EDGE": len(edges), "FACE": len(faces)},
        "geselecteerd": {"VERT": [i for i, v in enumerate(verts) if v.select],
                         "EDGE": sum(1 for e in edges if e.select),
                         "FACE": sum(1 for f in faces if f.select)},
    }


def _mesh(arg, omg):
    naam = arg["object"]
    if naam not in omg._mesh:
        omg._mesh[naam] = mesh_gegevens(omg.objecten.get(naam))
    return omg._mesh[naam]


def modus_is(arg, omg):
    return omg.modus == arg


def selectiemodus(arg, omg):
    return omg.selectiemodus[("VERT", "EDGE", "FACE").index(arg)]


def mesh_selectie(arg, omg):
    """Aantal geselecteerde vertices/edges/faces; met alle_boven/alle_onder ook waar (lokale Z)."""
    m = _mesh(arg, omg)
    if m is None:
        return False
    sel = m["geselecteerd"][arg["soort"]]
    n = len(sel) if arg["soort"] == "VERT" else sel
    if n < arg.get("minimaal", 1) or n > arg.get("maximaal", 10 ** 9):
        return False
    if arg.get("alles") and n != m["aantal"][arg["soort"]]:
        return False
    gekozen = [m["co"][i] for i in m["geselecteerd"]["VERT"]]
    if "alle_boven" in arg and not (gekozen and all(c.z > arg["alle_boven"] for c in gekozen)):
        return False
    if "alle_onder" in arg and not (gekozen and all(c.z < arg["alle_onder"] for c in gekozen)):
        return False
    return True


def mesh_aantal(arg, omg):
    m = _mesh(arg, omg)
    if m is None:
        return False
    n = m["aantal"][arg["soort"]]
    return arg.get("minimaal", 0) <= n <= arg.get("maximaal", 10 ** 9)


def mesh_gegroeid(arg, omg):
    """Er zijn minstens `minimaal` vertices/edges/faces bijgekomen sinds het stapbegin (extrude, loop cut)."""
    m = _mesh(arg, omg)
    begin = omg.start_mesh_aantal.get(arg["object"])
    return m is not None and begin is not None and m["aantal"][arg["soort"]] - begin[arg["soort"]] >= arg["minimaal"]


def mesh_vervormd(arg, omg):
    """Minstens één vertex is minstens `minimaal` verschoven sinds het stapbegin (zelfde aantal vertices)."""
    m = _mesh(arg, omg)
    begin = omg.start_vertices.get(arg["object"])
    if m is None or begin is None or len(begin) != len(m["co"]):
        return False
    return max(((a - b).length for a, b in zip(m["co"], begin)), default=0.0) >= arg["minimaal"]


def _wereld_co(arg, omg):
    m = _mesh(arg, omg)
    obj = omg.objecten.get(arg["object"])
    if m is None or obj is None or not m["co"]:
        return None
    return [obj.matrix_world @ c for c in m["co"]]


def hoogste_vertex(arg, omg):
    co = _wereld_co(arg, omg)
    return co is not None and max(c.z for c in co) >= arg["minimaal"]


def punt_boven(arg, omg):
    """Het hoogste deel van de mesh is een punt: minstens `hoogte` hoog en hoogstens `breedte` breed."""
    co = _wereld_co(arg, omg)
    if co is None:
        return False
    top = max(c.z for c in co)
    bovenste = [c for c in co if c.z >= top - 0.05]
    breed = max(max(c.x for c in bovenste) - min(c.x for c in bovenste),
                max(c.y for c in bovenste) - min(c.y for c in bovenste))
    return top >= arg["hoogte"] and breed <= arg["breedte"]


def mesh_breedte(arg, omg):
    """Afmeting van de mesh langs een wereld-as (bijv. een uitbouw maakt hem breder)."""
    co = _wereld_co(arg, omg)
    if co is None:
        return False
    i = "XYZ".index(arg["as"])
    return max(c[i] for c in co) - min(c[i] for c in co) >= arg["minimaal"]


def _vlakken(obj):
    """[(normaal, middelpunt)] in lokale coördinaten, ook in Edit Mode."""
    if obj is None or obj.type != 'MESH':
        return None
    if obj.mode == 'EDIT':
        bm = bmesh.from_edit_mesh(obj.data)
        bm.normal_update()
        return [(f.normal.copy(), f.calc_center_median()) for f in bm.faces]
    return [(p.normal.copy(), p.center.copy()) for p in obj.data.polygons]


def normalen_buiten(arg, omg):
    """Alle normalen wijzen naar buiten (van het midden af). Klopt voor bolle vormen zoals een kubus of cilinder."""
    vlakken = _vlakken(omg.objecten.get(arg["object"]))
    if not vlakken:
        return False
    midden = sum((c for _, c in vlakken), Vector()) / len(vlakken)
    return all(n.dot(c - midden) > 0 for n, c in vlakken)


def _modifier(arg, omg):
    obj = omg.objecten.get(arg["object"])
    if obj is None:
        return None
    return next((m for m in obj.modifiers if m.type == arg["soort"]), None)


def modifier(arg, omg):
    return _modifier(arg, omg) is not None


def modifier_eigenschap(arg, omg):
    mod = _modifier(arg, omg)
    waarde = _lees_pad(arg["pad"], omg, begin=mod) if mod is not None else None
    if waarde is None:
        return False
    if "is" in arg and waarde != arg["is"]:
        return False
    if "bij" in arg and abs(waarde - arg["bij"]) > 1e-3:
        return False
    if "groter_dan" in arg and not waarde > arg["groter_dan"]:
        return False
    return "kleiner_dan" not in arg or waarde < arg["kleiner_dan"]


def glad(arg, omg):
    """Shade Smooth: alle vlakken glad getekend."""
    obj = omg.objecten.get(arg["object"])
    if obj is None or obj.type != 'MESH' or obj.mode == 'EDIT' or not obj.data.polygons:
        return False
    return all(p.use_smooth for p in obj.data.polygons)


def properties_tab(arg, omg):
    return omg.properties_tab == arg


def hol(arg, omg):
    """Er is een vlak dat omhoog wijst en minstens `diepte` onder de bovenkant ligt: een bak of mok."""
    obj = omg.objecten.get(arg["object"])
    vlakken = _vlakken(obj)
    if not vlakken:
        return False
    rot = obj.matrix_world.to_3x3()
    wereld = [((rot @ n).normalized(), obj.matrix_world @ c) for n, c in vlakken]
    top = max(c.z for _, c in wereld)
    return any(n.z > 0.9 and c.z < top - arg["diepte"] for n, c in wereld)


def in_camerabeeld(arg, omg):
    """Het object (zijn hele omhullende doos) staat in beeld van de actieve camera."""
    from bpy_extras.object_utils import world_to_camera_view
    obj = omg.objecten.get(arg["object"])
    if obj is None or omg.scene is None or omg.scene.camera is None:
        return False
    marge = arg.get("marge", 0.0)
    for hoek in obj.bound_box:
        p = world_to_camera_view(omg.scene, omg.scene.camera, obj.matrix_world @ Vector(hoek))
        if p.z <= 0 or not (marge <= p.x <= 1 - marge and marge <= p.y <= 1 - marge):
            return False
    return True


def speelt(arg, omg):
    return omg.speelt


def gerenderd(arg, omg):
    return "render" in omg.gebeurtenissen


def animatie_gerenderd(arg, omg):
    return "render_animatie" in omg.gebeurtenissen


def keyframes(arg, omg):
    """Minstens `minimaal` verschillende frames met een keyframe op dit object."""
    frames = set()
    for fc in _bochten(omg.objecten.get(arg["object"])):
        frames.update(round(k.co.x) for k in fc.keyframe_points)
    return len(frames) >= arg["minimaal"]


def _bochten(obj):
    """Alle F-Curves van een object. Blender 5 bewaart ze in lagen, via de kanalen van de slot."""
    anim = obj.animation_data if obj is not None else None
    if anim is None or anim.action is None:
        return []
    try:
        return list(anim.action.fcurves)
    except AttributeError:
        return [fc for laag in anim.action.layers for strip in laag.strips
                for bag in strip.channelbags for fc in bag.fcurves]


def _bocht(arg, omg):
    index = arg.get("index", 0)
    return next((fc for fc in _bochten(omg.objecten.get(arg["object"]))
                 if fc.data_path == arg["pad"] and fc.array_index == index), None)


def keyframe_op(arg, omg):
    """Een keyframe op dit frame (met `later`: op dit frame of later)."""
    for fc in _bochten(omg.objecten.get(arg["object"])):
        for k in fc.keyframe_points:
            if round(k.co.x) == arg["frame"] or (arg.get("later") and k.co.x >= arg["frame"]):
                return True
    return False


def fcurve_waarde(arg, omg):
    """De waarde van een kanaal op een frame, bijv. de hoogte (location, index 2) op frame 13."""
    fc = _bocht(arg, omg)
    if fc is None:
        return False
    waarde = fc.evaluate(arg["frame"])
    return arg.get("minimaal", -1e9) <= waarde <= arg.get("maximaal", 1e9)


def animatie_verandert(arg, omg):
    """Een kanaal (bijv. scale) krijgt in de animatie echt verschillende waarden."""
    for fc in _bochten(omg.objecten.get(arg["object"])):
        waarden = [k.co.y for k in fc.keyframe_points]
        if fc.data_path == arg["pad"] and waarden and max(waarden) - min(waarden) >= arg["minimaal"]:
            return True
    return False


def interpolatie(arg, omg):
    """Alle keyframes (behalve de laatste per kanaal) hebben dit soort overgang, bijv. LINEAR."""
    pad = arg.get("pad", "location")
    bochten = [fc for fc in _bochten(omg.objecten.get(arg["object"])) if fc.data_path == pad]
    return bool(bochten) and all(k.interpolation == arg["soort"] for fc in bochten for k in fc.keyframe_points[:-1])


def keyframes_geselecteerd(arg, omg):
    aantal = sum(1 for fc in _bochten(omg.objecten.get(arg["object"])) for k in fc.keyframe_points
                 if k.select_control_point)
    return aantal >= arg["minimaal"]


def handle_soort(arg, omg):
    """De handles van het keyframe op dit frame zijn van dit soort, bijv. VECTOR (een scherpe knik)."""
    fc = _bocht(arg, omg)
    if fc is None:
        return False
    return any(round(k.co.x) == arg["frame"] and k.handle_left_type == arg["soort"] and k.handle_right_type == arg["soort"]
               for k in fc.keyframe_points)


def botten(arg, omg):
    obj = omg.objecten.get(arg["object"])
    if obj is None or obj.type != 'ARMATURE':
        return False
    return len(obj.data.edit_bones if obj.mode == 'EDIT' else obj.data.bones) >= arg["minimaal"]


def pose_gedraaid(arg, omg):
    """Een bot staat in Pose Mode minstens zoveel graden gedraaid ten opzichte van zijn rustpositie."""
    obj = omg.objecten.get(arg["object"])
    if obj is None or obj.type != 'ARMATURE':
        return False
    return any(math.degrees(b.matrix_basis.to_quaternion().angle) >= arg["minimaal"] for b in obj.pose.bones)


def gewichten(arg, omg):
    """Een mesh volgt het armature: kind ervan, met een Armature-modifier en vertex groups."""
    obj, arm = omg.objecten.get(arg["object"]), omg.objecten.get(arg["armatuur"])
    if obj is None or arm is None or obj.parent != arm or not obj.vertex_groups:
        return False
    return any(m.type == 'ARMATURE' and m.object == arm for m in obj.modifiers)


def bestand_bewaard(arg, omg):
    """Er staat een nieuw bestand (bijv. .png of .mp4) in Afbeeldingen/Blenama4D, gemaakt na het stapbegin."""
    import time
    from .. import platform
    map_ = platform.afbeeldingenmap()
    if not map_.exists():
        return False
    grens = time.time() - (time.monotonic() - omg.stap_begin) - 1.0
    return any(p.suffix.lower() in arg["extensies"] and p.stat().st_mtime >= grens
               for p in map_.iterdir() if p.is_file())


def _boom(arg, omg):
    """De node tree van het actieve materiaal van een object, of (`boom: geometrie`) van zijn Geometry Nodes-modifier."""
    if arg.get("boom") == "compositor":
        return omg.scene.compositing_node_group
    obj = omg.objecten.get(arg["object"])
    if arg.get("boom") == "geometrie":
        mod = next((m for m in obj.modifiers if m.type == 'NODES'), None) if obj is not None else None
        return mod.node_group if mod is not None else None
    mat = obj.active_material if obj is not None else None
    return mat.node_tree if mat is not None else None


def _node(boom, soort):
    return next((n for n in boom.nodes if n.bl_idname == soort), None) if boom is not None else None


def _waarde(socket):
    waarde = getattr(socket, "default_value", None)
    try:
        return tuple(waarde)
    except TypeError:
        return waarde


def _afwijking(a, b):
    if isinstance(a, tuple) and isinstance(b, tuple):
        return max(abs(x - y) for x, y in zip(a[:3], b[:3]))
    return abs(a - b)


def node_toestand(obj):
    """Plek en invoerwaarden van alle nodes in het materiaal van `obj` (start van een stap)."""
    mat = obj.active_material
    if mat is None or mat.node_tree is None:
        return {}
    return {n.name: {"plek": n.location.copy(),
                     "invoer": {s.name: _waarde(s) for s in n.inputs if hasattr(s, "default_value")}}
            for n in mat.node_tree.nodes}


def materiaal(arg, omg):
    obj = omg.objecten.get(arg["object"])
    return obj is not None and obj.active_material is not None


def shader_invoer(arg, omg):
    """Een invoer van een shader-node, bijv. Roughness ≤ 0,2 of Base Color veranderd.

    Met `gekoppeld` moet er een node van dat soort aan hangen (bijv. een Image Texture aan
    Base Color). Een gekoppelde invoer telt niet mee voor waarden: zijn eigen waarde is dan niet te zien.
    """
    node = _node(_boom(arg, omg), arg.get("node", "ShaderNodeBsdfPrincipled"))
    socket = node.inputs.get(arg["invoer"]) if node is not None else None
    if socket is None:
        return False
    if "gekoppeld" in arg:
        return socket.is_linked and socket.links[0].from_node.bl_idname == arg["gekoppeld"]
    if socket.is_linked:
        return False
    waarde = _waarde(socket)
    if "minimaal" in arg and not waarde >= arg["minimaal"]:
        return False
    if "maximaal" in arg and not waarde <= arg["maximaal"]:
        return False
    if arg.get("veranderd"):
        start = omg.start_nodes.get(arg["object"], {}).get(node.name, {}).get("invoer", {}).get(socket.name)
        if start is None or _afwijking(waarde, start) < 0.02:
            return False
    return True


def kleuren_verschillend(arg, omg):
    """Elk object heeft een eigen Base Color: niet het standaardgrijs en duidelijk anders dan de rest."""
    kleuren = []
    for naam in arg["objecten"]:
        node = _node(_boom({"object": naam}, omg), "ShaderNodeBsdfPrincipled")
        socket = node.inputs.get("Base Color") if node is not None else None
        if socket is None or socket.is_linked:
            return False
        kleur = _waarde(socket)
        if _afwijking(kleur, (0.8, 0.8, 0.8)) < 0.05:
            return False
        kleuren.append(kleur)
    afstand = arg.get("afstand", 0.15)
    return all(_afwijking(a, b) >= afstand for i, a in enumerate(kleuren) for b in kleuren[i + 1:])


def node_bestaat(arg, omg):
    boom = _boom(arg, omg)
    if boom is None:
        return False
    nodes = [n for n in boom.nodes if n.bl_idname == arg["node"]]
    if arg.get("afbeelding"):
        nodes = [n for n in nodes if getattr(n, "image", None) is not None]
    return len(nodes) >= arg.get("minimaal", 1)


def node_verbonden(arg, omg):
    """Een verbinding van een node van soort `van` naar een node van soort `naar` (eventueel per socket)."""
    boom = _boom(arg, omg)
    if boom is None:
        return False
    return any(link.from_node.bl_idname == arg["van"] and link.to_node.bl_idname == arg["naar"]
               and arg.get("uitvoer", link.from_socket.name) == link.from_socket.name
               and arg.get("invoer", link.to_socket.name) == link.to_socket.name
               and link.is_valid and not link.is_muted
               for link in boom.links)


def node_invoer(arg, omg):
    """Een getal of vector in een node, als er geen lijn op zit. `niet`: juist niet meer deze waarde."""
    node = _node(_boom(arg, omg), arg["node"])
    socket = node.inputs.get(arg["invoer"]) if node is not None else None
    if socket is None or socket.is_linked:
        return False
    waarde = _waarde(socket)
    if "niet" in arg:
        niet = tuple(arg["niet"]) if isinstance(arg["niet"], list) else arg["niet"]
        return _afwijking(waarde, niet) > 1e-3
    return arg.get("groter_dan", waarde - 1) < waarde < arg.get("kleiner_dan", waarde + 1)


def instances(arg, omg):
    """Minstens `minimaal` instances die dit object maakt met Geometry Nodes."""
    obj = omg.objecten.get(arg["object"])
    if obj is None:
        return False
    teller = 0
    for item in bpy.context.evaluated_depsgraph_get().object_instances:
        if item.is_instance and item.parent is not None and item.parent.original == obj:
            teller += 1
            if teller >= arg["minimaal"]:
                return True
    return False


def afbeelding_non_color(arg, omg):
    """Een Image Texture met deze afbeelding, gelezen als gegevens en niet als kleur (normal map)."""
    boom = _boom(arg, omg)
    return boom is not None and any(
        n.bl_idname == "ShaderNodeTexImage" and n.image is not None and n.image.name.startswith(arg["naam_begint"])
        and n.image.colorspace_settings.name == "Non-Color" for n in boom.nodes)


def node_geselecteerd(arg, omg):
    boom = _boom(arg, omg)
    actief = boom.nodes.active if boom is not None else None
    return actief is not None and actief.bl_idname == arg["node"] and actief.select


def node_verplaatst(arg, omg):
    node = _node(_boom(arg, omg), arg["node"])
    start = omg.start_nodes.get(arg["object"], {}).get(node.name) if node is not None else None
    return start is not None and (node.location - start["plek"]).length >= arg["minimaal"]


def node_beeld_veranderd(arg, omg):
    """Ingezoomd, uitgezoomd of geschoven in de Shader Editor (relatief aan de breedte van het beeld)."""
    if omg.node_beeld is None or omg.start_node_beeld is None:
        return False
    x0, y0, x1, y1 = omg.start_node_beeld
    nx0, ny0, nx1, ny1 = omg.node_beeld
    breedte = max(1e-6, x1 - x0)
    zoom = abs((nx1 - nx0) / breedte - 1.0)
    schuif = math.hypot((nx0 + nx1 - x0 - x1) / 2, (ny0 + ny1 - y0 - y1) / 2) / breedte
    return max(zoom, schuif) >= arg["minimaal"]


def kleurverloop_gekleurd(arg, omg):
    """Een Color Ramp met minstens één echte kleur (niet zwart, wit of grijs)."""
    boom = _boom(arg, omg)
    if boom is None:
        return False
    return any(max(e.color[:3]) - min(e.color[:3]) >= 0.15
               for n in boom.nodes if n.bl_idname == "ShaderNodeValToRGB" for e in n.color_ramp.elements)


def node_afbeelding(arg, omg):
    """Een Image Texture met een afbeelding van dit soort (bijv. COLOR_GRID) of met deze naam."""
    boom = _boom(arg, omg)
    if boom is None:
        return False
    for node in boom.nodes:
        beeld = getattr(node, "image", None)
        if node.bl_idname != "ShaderNodeTexImage" or beeld is None:
            continue
        if "soort" in arg and (beeld.source != 'GENERATED' or beeld.generated_type not in arg["soort"]):
            continue
        if "naam_begint" in arg and not beeld.name.lower().startswith(arg["naam_begint"]):
            continue
        return True
    return False


def _bm(obj):
    """(bmesh, tijdelijk?) van een mesh, ook in Edit Mode; None bij te grote meshes."""
    if obj is None or obj.type != 'MESH' or len(obj.data.vertices) > 5000:
        return None, False
    if obj.mode == 'EDIT':
        return bmesh.from_edit_mesh(obj.data), False
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    return bm, True


def uv_coordinaten(obj):
    """[(u, v)] per loop van de actieve UV-map, of None als die er niet is."""
    if obj is None or obj.type != 'MESH' or obj.data.uv_layers.active is None:
        return None
    bm, tijdelijk = _bm(obj)
    if bm is None:
        return None
    laag = bm.loops.layers.uv.active
    uit = [tuple(l[laag].uv) for f in bm.faces for l in f.loops] if laag is not None else None
    if tijdelijk:
        bm.free()
    return uit


def uv_veranderd(arg, omg):
    """De UV-vorm is anders dan bij het begin van de stap (uitgevouwen, verplaatst, geschaald)."""
    nu = uv_coordinaten(omg.objecten.get(arg["object"]))
    start = omg.start_uv.get(arg["object"])
    if nu is None or start is None:
        return False
    if len(nu) != len(start):
        return True
    grens = arg.get("minimaal", 0.01)
    return any(abs(a[0] - b[0]) > grens or abs(a[1] - b[1]) > grens for a, b in zip(nu, start))


def _breedte(uv):
    return max(max(u for u, _ in uv) - min(u for u, _ in uv), max(v for _, v in uv) - min(v for _, v in uv))


def uv_grootte(arg, omg):
    """Hoe groot de UV-vorm is op de afbeelding, als factor van de grootte bij het begin van de stap."""
    nu = uv_coordinaten(omg.objecten.get(arg["object"]))
    start = omg.start_uv.get(arg["object"])
    if not nu or not start:
        return False
    factor = _breedte(nu) / max(_breedte(start), 1e-6)
    return factor < arg.get("kleiner_dan", float("inf")) and factor > arg.get("groter_dan", 0.0)


def uv_beeld_veranderd(arg, omg):
    if omg.uv_beeld is None or omg.start_uv_beeld is None:
        return False
    return abs(omg.uv_beeld[0] / max(omg.start_uv_beeld[0], 1e-6) - 1.0) >= arg["minimaal"]


def seams(arg, omg):
    obj = omg.objecten.get(arg["object"])
    bm, tijdelijk = _bm(obj)
    if bm is None:
        return False
    aantal = sum(1 for e in bm.edges if e.seam)
    if tijdelijk:
        bm.free()
    return aantal >= arg["minimaal"]


def uv_eilanden(arg, omg):
    """Aantal losse stukken in de UV-vorm: vlakken horen bij elkaar als hun gedeelde rand ook in UV aansluit."""
    bm, tijdelijk = _bm(omg.objecten.get(arg["object"]))
    if bm is None:
        return False
    laag = bm.loops.layers.uv.active
    if laag is None:
        if tijdelijk:
            bm.free()
        return False
    bm.faces.index_update()
    ouder = {f.index: f.index for f in bm.faces}

    def wortel(i):
        while ouder[i] != i:
            ouder[i] = ouder[ouder[i]]
            i = ouder[i]
        return i
    for f in bm.faces:
        for l in f.loops:
            ander = l.link_loop_radial_next
            if ander == l:
                continue
            a0, a1 = l[laag].uv, l.link_loop_next[laag].uv
            b0, b1 = ander.link_loop_next[laag].uv, ander[laag].uv
            if (a0 - b0).length < 1e-4 and (a1 - b1).length < 1e-4:
                ouder[wortel(f.index)] = wortel(ander.face.index)
    aantal = len({wortel(i) for i in ouder})
    if tijdelijk:
        bm.free()
    return arg.get("minimaal", 1) <= aantal <= arg.get("maximaal", 10 ** 9)


def uv_niet_uitgerekt(arg, omg):
    """Vierkantjes blijven vierkant: per vlak is de verhouding UV-lengte / echte lengte overal gelijk."""
    bm, tijdelijk = _bm(omg.objecten.get(arg["object"]))
    if bm is None:
        return False
    laag = bm.loops.layers.uv.active
    goed, totaal = 0, 0
    marge = arg.get("marge", 0.25)
    if laag is not None:
        for f in bm.faces:
            verhoudingen = []
            for l in f.loops:
                lengte = l.edge.calc_length()
                if lengte > 1e-5:
                    verhoudingen.append((l[laag].uv - l.link_loop_next[laag].uv).length / lengte)
            if not verhoudingen:
                continue
            totaal += 1
            klein, groot = min(verhoudingen), max(verhoudingen)
            if klein > 1e-6 and groot / klein <= 1.0 + marge:
                goed += 1
    if tijdelijk:
        bm.free()
    return totaal > 0 and goed / totaal >= 0.9


def modaal_geannuleerd(arg, omg):
    """De operator liep (bijv. G) en is gestopt zonder dat het object verplaatst is: geannuleerd."""
    geheugen = omg.geheugen.setdefault("modaal", {"bezig": False, "begin": None, "gelukt": False})
    obj = omg.objecten.get(arg["object"])
    bezig = operatornaam(arg["operator"]) in omg.modaal
    if obj is not None:
        if bezig and not geheugen["bezig"]:
            geheugen["begin"] = obj.location.copy()
        elif not bezig and geheugen["bezig"] and geheugen["begin"] is not None:
            if (obj.location - geheugen["begin"]).length < 1e-4:
                geheugen["gelukt"] = True
    geheugen["bezig"] = bezig
    return geheugen["gelukt"]


# --- Geavanceerd modelleren: sculpten, vlakken tellen, curves en Booleans --------------------

def kwast_stand(scene):
    """(grootte, naam) van de sculpt-kwast. De grootte staat in de kwast of, gedeeld, in de instellingen."""
    paint = scene.tool_settings.sculpt
    kwast = paint.brush if paint is not None else None
    if kwast is None:
        return None
    samen = paint.unified_paint_settings
    return (samen.size if samen.use_unified_size else kwast.size, kwast.name)


def kwast_grootte_veranderd(arg, omg):
    nu = kwast_stand(omg.scene)
    return nu is not None and omg.start_kwast is not None and nu[0] != omg.start_kwast[0]


def kwast_anders(arg, omg):
    nu = kwast_stand(omg.scene)
    return nu is not None and omg.start_kwast is not None and nu[1] != omg.start_kwast[1]


def klei_richting(arg, omg):
    """Een bult (uit) of een deuk (in): een vertex ligt `minimaal` verder van of dichter bij het midden dan bij stapbegin."""
    m = _mesh(arg, omg)
    begin = omg.start_vertices.get(arg["object"])
    if m is None or begin is None or len(begin) != len(m["co"]):
        return False
    teken = 1.0 if arg["richting"] == "uit" else -1.0
    return max((teken * (a.length - b.length) for a, b in zip(m["co"], begin)), default=0.0) >= arg["minimaal"]


def vlakken(arg, omg):
    """Het aantal vlakken na de modifiers: wat je ziet, en wat de statistieken laten zien."""
    obj = omg.objecten.get(arg["object"])
    if obj is None or obj.type != 'MESH':
        return False
    n = len(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons)
    return arg.get("minimaal", 0) <= n <= arg.get("maximaal", n)


def curve_coordinaten(obj):
    """De punten van een curve, ook in Edit Mode (Blender geeft dan de bewerkte punten)."""
    if obj is None or obj.type != 'CURVE':
        return []
    return [p.co.xyz.copy() for spline in obj.data.splines
            for p in (spline.bezier_points if spline.type == 'BEZIER' else spline.points)]


def curve_punten(arg, omg):
    return len(curve_coordinaten(omg.objecten.get(arg["object"]))) >= arg["minimaal"]


def curve_vervormd(arg, omg):
    nu = curve_coordinaten(omg.objecten.get(arg["object"]))
    begin = omg.start_curve.get(arg["object"])
    if not nu or begin is None or len(nu) != len(begin):
        return False
    return max((a - b).length for a, b in zip(nu, begin)) >= arg["minimaal"]


def curve_dikte(arg, omg):
    obj = omg.objecten.get(arg["object"])
    return obj is not None and obj.type == 'CURVE' and obj.data.bevel_depth >= arg["minimaal"]


def boolean_met(arg, omg):
    """Een Boolean-modifier met dit object als mes. Een object kan er meer hebben."""
    obj = omg.objecten.get(arg["object"])
    return obj is not None and any(m.type == 'BOOLEAN' and m.object is not None and m.object.name == arg["mes"]
                                   for m in obj.modifiers)


# --- Simulaties ------------------------------------------------------------------------------

def _geevalueerd(obj):
    return obj.evaluated_get(bpy.context.evaluated_depsgraph_get())


def rigid_body(arg, omg):
    obj = omg.objecten.get(arg["object"])
    lichaam = obj.rigid_body if obj is not None else None
    return lichaam is not None and arg.get("soort", lichaam.type) == lichaam.type


def hoogte(arg, omg):
    """Waar een object nu echt staat, ook tijdens een simulatie (de oorsprong, in meters boven nul)."""
    obj = omg.objecten.get(arg["object"])
    if obj is None:
        return False
    z = _geevalueerd(obj).matrix_world.translation.z
    return arg.get("minimaal", z) <= z <= arg.get("maximaal", z)


def simulatie_vervormd(arg, omg):
    """Een simulatie (bijv. Cloth) heeft de vorm veranderd: wat je ziet, wijkt af van de mesh zelf."""
    obj = omg.objecten.get(arg["object"])
    if obj is None or obj.type != 'MESH':
        return False
    getekend = _geevalueerd(obj).data.vertices
    if len(getekend) != len(obj.data.vertices):
        return False
    return max(((a.co - b.co).length for a, b in zip(getekend, obj.data.vertices)), default=0.0) >= arg["minimaal"]


def deeltjes_ver(arg, omg):
    """Een levend deeltje is minstens `minimaal` van het object vandaan: de simulatie loopt echt."""
    obj = omg.objecten.get(arg["object"])
    if obj is None or not obj.particle_systems:
        return False
    plek = obj.matrix_world.translation
    return any(p.alive_state == 'ALIVE' and (p.location - plek).length >= arg["minimaal"]
               for p in _geevalueerd(obj).particle_systems[0].particles)


def mesh_hoogste(arg, omg):
    """Het hoogste punt zoals je het ziet. Blijft een doek hangen, of valt het er dwars doorheen?"""
    obj = omg.objecten.get(arg["object"])
    if obj is None or obj.type != 'MESH':
        return False
    matrix = obj.matrix_world
    return max(((matrix @ v.co).z for v in _geevalueerd(obj).data.vertices), default=-1e9) >= arg["minimaal"]


# --- Afwerking -------------------------------------------------------------------------------

def _video_strips(omg):
    editor = omg.scene.sequence_editor
    return list(editor.strips_all) if editor is not None else []


def strips(arg, omg):
    n = len(_video_strips(omg))
    return arg.get("minimaal", 0) <= n <= arg.get("maximaal", n)


def strips_op_rij(arg, omg):
    """Minstens twee clips, en de ene begint pas als de vorige klaar is."""
    rij = sorted(_video_strips(omg), key=lambda s: s.left_handle)
    return len(rij) >= 2 and all(a.right_handle <= b.left_handle for a, b in zip(rij, rij[1:]))


PREDICATEN = {naam: functie for naam, functie in globals().items()
              if callable(functie) and not naam.startswith("_") and naam not in
              {"evalueer", "operatornaam", "Kijk", "Omgeving", "Quaternion", "Vector", "dataclass", "field",
               "mesh_gegevens", "node_toestand", "uv_coordinaten", "kwast_stand", "curve_coordinaten"}}


def evalueer(pred, omg):
    naam, arg = next(iter(pred.items()))
    return bool(PREDICATEN[naam](arg if arg is not None else {}, omg))
