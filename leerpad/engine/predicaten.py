# SPDX-License-Identifier: GPL-3.0-or-later
"""Predicaten: "is de stap gelukt?", gemeten aan de toestand en niet aan knoppen (§2.5, D-07).

Elk predicaat krijgt zijn argument uit de les en een `Omgeving` met de huidige toestand,
de toestand bij het begin van de stap, de gebeurtenissen (knoppen, undo) en een geheugen
per stap voor predicaten die iets moeten onthouden (bijv. welke stippen al bekeken zijn).
De namen en argumenten staan ook in schema.py; een test bewaakt dat ze gelijk blijven.
"""

import math
from dataclasses import dataclass, field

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
    gebeurtenissen: set = field(default_factory=set)
    geheugen: dict = field(default_factory=dict)
    modaal: set = field(default_factory=set)            # namen van lopende modale operators
    projecteer: object = None                           # punt → (x, y) in de viewport, of None
    regiogrootte: tuple = (1, 1)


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


PREDICATEN = {naam: functie for naam, functie in globals().items()
              if callable(functie) and not naam.startswith("_") and naam not in
              {"evalueer", "operatornaam", "Kijk", "Omgeving", "Quaternion", "Vector", "dataclass", "field"}}


def evalueer(pred, omg):
    naam, arg = next(iter(pred.items()))
    return bool(PREDICATEN[naam](arg if arg is not None else {}, omg))
