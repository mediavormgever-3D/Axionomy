# SPDX-License-Identifier: GPL-3.0-or-later
"""Preview-demo's (§2.9, D-17): korte animaties vóór een hoofdstuk, die zichzelf opruimen.

Een hoofdstuk heeft een `demo.py` met één functie `demo(d)`. Daarin bouwt het met de
hulpfuncties van `Demo` een tijdlijn, bijvoorbeeld:

    def demo(d):
        kubus = d.kubus(plek=(0, 0, 1))
        d.verschijn(kubus, 0.5)
        d.draai(kubus, 2.0, duur=1.5)
        d.spring(kubus, 4.0)

De motor speelt de tijdlijn af met een timer (geen keyframes, dus niets in de tijdlijn van
de student) en verwijdert na afloop alles wat de demo maakte.
"""

import importlib.util
import math

import bpy
from mathutils import Euler, Quaternion, Vector

from . import scene


AANZICHTEN = {
    "voor": Euler((math.radians(90), 0, 0)),
    "zij": Euler((math.radians(90), 0, math.radians(90))),
    "boven": Euler((0, 0, 0)),
    "schuin": Euler((math.radians(65), 0, math.radians(35))),
}


def _zacht(f):
    f = min(1.0, max(0.0, f))
    return f * f * (3 - 2 * f)


class Demo:
    def __init__(self, space):
        self.space = space
        self.acties = []      # (begin, duur, functie(f))
        self.objecten = []
        self.lijnen = []      # markeringen voor ui/aanwijzen
        self.einde = 0.0
        self.map = None       # map van het hoofdstuk (voor textures)
        self.materialen = []
        self.afbeeldingen = []
        self.shading = None   # oorspronkelijke weergave, als de demo die verandert
        self.decor = {"Floor"}  # objecten uit de beginscene die tijdens de demo zichtbaar blijven

    # --- bouwstenen ------------------------------------------------------------------------

    def _actie(self, begin, duur, functie):
        self.acties.append((begin, max(duur, 1e-3), functie))
        self.einde = max(self.einde, begin + duur)

    def kubus(self, plek=(0.0, 0.0, 1.0), grootte=2.0, onderverdeling=0):
        obj = scene.maak_kubus("Demo-kubus", plek, grootte, onderverdeling)
        obj.scale = (0.0, 0.0, 0.0)
        obj["_leerpad_demo"] = True
        self.objecten.append(obj.name)
        return obj.name

    def pijl(self, plek=(0.0, 0.0, 1.0)):
        obj = scene.maak_pijl("Demo-pijl", plek)
        obj.scale = (0.0, 0.0, 0.0)
        self.objecten.append(obj.name)
        return obj.name

    def plank(self, plek=(0.0, 0.0, 1.0), afmeting=(1.0, 0.1, 2.0)):
        obj = scene.maak_plank("Demo-plank", plek, afmeting)
        obj.scale = (0.0, 0.0, 0.0)
        self.objecten.append(obj.name)
        return obj.name

    def bol(self, plek=(0.0, 0.0, 1.0)):
        obj = scene.maak_bol("Demo-bol", plek)
        obj.scale = (0.0, 0.0, 0.0)
        self.objecten.append(obj.name)
        return obj.name

    def cilinder(self, plek=(0.0, 0.0, 1.0)):
        obj = scene.maak_cilinder("Demo-cilinder", plek)
        obj.scale = (0.0, 0.0, 0.0)
        self.objecten.append(obj.name)
        return obj.name

    def klei(self, plek=(0.0, 0.0, 1.6), onderverdeling=5, bobbels=False):
        obj = scene.maak_klei("Demo-klei", plek, onderverdeling, bobbels)
        obj.scale = (0.0, 0.0, 0.0)
        obj["_leerpad_demo"] = True
        self.objecten.append(obj.name)
        return obj.name

    def curve(self, punten, plek=(0.0, 0.0, 0.0)):
        """Een Bezier-lijn door `punten`; zonder dikte, dat doet `dikte`."""
        data = bpy.data.curves.new("Demo-curve", 'CURVE')
        data.dimensions = '3D'
        data.bevel_resolution = 4
        spline = data.splines.new('BEZIER')
        spline.bezier_points.add(len(punten) - 1)
        for punt, co in zip(spline.bezier_points, punten):
            punt.co = co
            punt.handle_left_type = punt.handle_right_type = 'AUTO'
        obj = bpy.data.objects.new("Demo-curve", data)
        obj.location = plek
        bpy.context.scene.collection.objects.link(obj)
        obj["_leerpad_demo"] = True
        self.objecten.append(obj.name)
        return obj.name

    def _obj(self, naam):
        return bpy.data.objects.get(naam)

    # --- geavanceerd modelleren ------------------------------------------------------------

    def boetseer(self, naam, begin, duur, punt, kracht=0.5, breedte=0.5):
        """Een bult (met negatieve kracht: een deuk) groeit rond `punt`, zoals een kwast dat doet."""
        basis, doel = [], Vector(punt)

        def zet(f):
            obj = self._obj(naam)
            if obj is None:
                return
            if not basis:
                basis.extend(v.co.copy() for v in obj.data.vertices)
            for v, b in zip(obj.data.vertices, basis):
                d = (b - doel).length
                if d < 3.0 * breedte:
                    v.co = b + b.normalized() * kracht * min(1.0, f) * math.exp(-(d / breedte) ** 2)
            obj.data.update()
        self._actie(begin, duur, zet)

    def modifier(self, naam, begin, soort, **instellingen):
        """Op tijdstip `begin` een modifier erbij, bijv. een Boolean met een ander object als mes."""
        def zet(_f):
            obj = self._obj(naam)
            if obj is None or obj.modifiers.get(f"Demo-{soort}") is not None:
                return
            mod = obj.modifiers.new(f"Demo-{soort}", soort)
            for veld, waarde in instellingen.items():
                setattr(mod, veld, self._obj(waarde) if veld == "object" else waarde)
        self._actie(begin, 0.01, zet)

    def verberg(self, naam, begin):
        def zet(_f):
            obj = self._obj(naam)
            if obj is not None:
                obj.hide_viewport = True
        self._actie(begin, 0.01, zet)

    def dikte(self, naam, begin, duur, naar):
        """Een curve wordt een buis."""
        def zet(f):
            obj = self._obj(naam)
            if obj is not None:
                obj.data.bevel_depth = naar * min(1.0, f)
        self._actie(begin, duur, zet)

    # --- materialen ------------------------------------------------------------------------

    def materiaal(self, naam, kleur=(0.8, 0.8, 0.8), metallic=0.0, roughness=0.5):
        """Meteen een materiaal (Principled BSDF) op het object."""
        mat = scene.maak_materiaal(self._obj(naam), "Demo-materiaal", kleur, metallic, roughness)
        self.materialen.append(mat.name)
        return mat.name

    def _bsdf(self, naam):
        obj = self._obj(naam)
        mat = obj.active_material if obj is not None else None
        return mat.node_tree.nodes.get("Principled BSDF") if mat is not None else None

    def kleur(self, naam, begin, duur, naar, invoer="Base Color"):
        """Een kleur van de Principled BSDF (bijv. Base Color of Emission Color) vloeiend naar een andere."""
        basis = {}

        def zet(f):
            bsdf = self._bsdf(naam)
            if bsdf is not None:
                socket = bsdf.inputs[invoer]
                basis.setdefault("kleur", Vector(socket.default_value[:3]))
                socket.default_value = (*basis["kleur"].lerp(Vector(naar), _zacht(f)), 1.0)
        self._actie(begin, duur, zet)

    def invoer(self, naam, begin, duur, invoer, naar):
        """Een getal van de Principled BSDF (bijv. Roughness) vloeiend naar een andere waarde."""
        basis = {}

        def zet(f):
            bsdf = self._bsdf(naam)
            if bsdf is not None:
                socket = bsdf.inputs[invoer]
                basis.setdefault("waarde", socket.default_value)
                socket.default_value = basis["waarde"] + (naar - basis["waarde"]) * _zacht(f)
        self._actie(begin, duur, zet)

    def afbeelding(self, naam, begin, bestand):
        """Op tijdstip `begin` een Image Texture aan Base Color: een bestand uit textures/, of "raster"."""
        def zet(_f):
            bsdf = self._bsdf(naam)
            if bsdf is None or bsdf.inputs["Base Color"].is_linked:
                return
            boom = bsdf.id_data
            node = boom.nodes.new("ShaderNodeTexImage")
            node.location = (bsdf.location.x - 320, bsdf.location.y)
            node.image = scene.laad_textuur(bestand)
            self.afbeeldingen.append(node.image.name)
            boom.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
        self._actie(begin, 0.01, zet)

    def ruis(self, naam, begin, kleuren, schaal=5.0):
        """Op tijdstip `begin` een Noise Texture via een Color Ramp (twee kleuren) aan Base Color."""
        def zet(_f):
            bsdf = self._bsdf(naam)
            if bsdf is None or bsdf.inputs["Base Color"].is_linked:
                return
            boom = bsdf.id_data
            ruis = boom.nodes.new("ShaderNodeTexNoise")
            ruis.inputs["Scale"].default_value = schaal
            ruis.location = (bsdf.location.x - 560, bsdf.location.y)
            verloop = boom.nodes.new("ShaderNodeValToRGB")
            verloop.location = (bsdf.location.x - 300, bsdf.location.y)
            for element, kleur in zip(verloop.color_ramp.elements, kleuren):
                element.color = (*kleur, 1.0)
            boom.links.new(ruis.outputs[0], verloop.inputs[0])
            boom.links.new(verloop.outputs["Color"], bsdf.inputs["Base Color"])
        self._actie(begin, 0.01, zet)

    def relief(self, naam, begin, schaal=12.0, sterkte=0.6):
        """Op tijdstip `begin` ruis op de Normal van het materiaal: hetzelfde model, ander licht."""
        def zet(_f):
            obj = self._obj(naam)
            mat = obj.active_material if obj is not None else None
            if mat is None or mat.node_tree.nodes.get("Demo-bump") is not None:
                return
            nodes, lijnen = mat.node_tree.nodes, mat.node_tree.links
            ruis, bump = nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeBump")
            bump.name = "Demo-bump"
            ruis.inputs["Scale"].default_value = schaal
            bump.inputs["Strength"].default_value = sterkte
            lijnen.new(ruis.outputs["Factor"], bump.inputs["Height"])
            lijnen.new(bump.outputs["Normal"], self._bsdf(naam).inputs["Normal"])
        self._actie(begin, 0.01, zet)

    def weergave(self, begin, soort):
        """Viewport Shading, bijv. MATERIAL: in Solid zijn materialen niet te zien. Na de demo terug."""
        def zet(_f):
            if self.shading is None:
                self.shading = self.space.shading.type
            self.space.shading.type = soort
        self._actie(begin, 0.01, zet)

    def verschijn(self, naam, begin, duur=0.6):
        def zet(f):
            obj = self._obj(naam)
            if obj:
                s = _zacht(f)
                obj.scale = (s, s, s)
        self._actie(begin, duur, zet)

    def draai(self, naam, begin, duur=1.5, graden=360.0):
        def zet(f):
            obj = self._obj(naam)
            if obj:
                obj.rotation_euler.z = math.radians(graden) * _zacht(f)
        self._actie(begin, duur, zet)

    def spring(self, naam, begin, duur=0.8, hoogte=1.5):
        basis = {}

        def zet(f):
            obj = self._obj(naam)
            if obj:
                basis.setdefault("z", obj.location.z)
                obj.location.z = basis["z"] + hoogte * math.sin(math.pi * min(1.0, f))
        self._actie(begin, duur, zet)

    def knijp(self, naam, begin, duur=1.0, factor=0.5):
        def zet(f):
            obj = self._obj(naam)
            if obj:
                s = 1.0 - (1.0 - factor) * math.sin(math.pi * min(1.0, f))
                obj.scale = (s, s, s)
        self._actie(begin, duur, zet)

    def schuif(self, naam, begin, duur, naar, gelijkmatig=False):
        """Verplaats vloeiend naar een plek (met `gelijkmatig`: met constante snelheid)."""
        basis = {}

        def zet(f):
            obj = self._obj(naam)
            if obj is not None:
                basis.setdefault("plek", obj.location.copy())
                obj.location = basis["plek"].lerp(Vector(naar), min(1.0, f) if gelijkmatig else _zacht(f))
        self._actie(begin, duur, zet)

    def draai_om(self, naam, begin, duur, graden, punt):
        """Draai rond een verticale as door `punt`, zoals een deur om zijn scharnier."""
        basis = {}

        def zet(f):
            obj = self._obj(naam)
            if obj is None:
                return
            basis.setdefault("plek", obj.location.copy())
            basis.setdefault("hoek", obj.rotation_euler.z)
            hoek = math.radians(graden) * _zacht(f)
            draai = Quaternion((0.0, 0.0, 1.0), hoek)
            obj.location = Vector(punt) + draai @ (basis["plek"] - Vector(punt))
            obj.rotation_euler.z = basis["hoek"] + hoek
        self._actie(begin, duur, zet)

    def klap(self, naam, begin, duur, graden, punt, as_):
        """Draai om een as door `punt`, zoals een zijkant van een doos die openklapt."""
        richting = Vector({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[as_])
        basis = {}

        def zet(f):
            obj = self._obj(naam)
            if obj is None:
                return
            basis.setdefault("plek", obj.location.copy())
            basis.setdefault("rot", obj.rotation_euler.to_quaternion())
            draai = Quaternion(richting, math.radians(graden) * _zacht(f))
            obj.location = Vector(punt) + draai @ (basis["plek"] - Vector(punt))
            obj.rotation_euler = (draai @ basis["rot"]).to_euler()
        self._actie(begin, duur, zet)

    def rek(self, naam, begin, duur=1.2, as_="Z", factor=2.0):
        """Uitrekken langs één as en weer terug."""
        i = "XYZ".index(as_)

        def zet(f):
            obj = self._obj(naam)
            if obj:
                s = [1.0, 1.0, 1.0]
                s[i] = 1.0 + (factor - 1.0) * math.sin(math.pi * min(1.0, f))
                obj.scale = s
        self._actie(begin, duur, zet)

    def kantel(self, naam, begin, duur=1.2, graden=45.0, as_="X"):
        """Draaien rond X of Y (draai() draait rond Z)."""
        i = "XYZ".index(as_)

        def zet(f):
            obj = self._obj(naam)
            if obj:
                obj.rotation_euler[i] = math.radians(graden) * _zacht(f)
        self._actie(begin, duur, zet)

    def buig(self, naam, begin, duur=1.5, graden=90.0):
        def zet(f):
            obj = self._obj(naam)
            if obj is None:
                return
            mod = obj.modifiers.get("Demo-buig") or obj.modifiers.new("Demo-buig", 'SIMPLE_DEFORM')
            mod.deform_method = 'BEND'
            mod.deform_axis = 'Z'
            mod.angle = math.radians(graden) * math.sin(math.pi * min(1.0, f))
        self._actie(begin, duur, zet)

    def lijn(self, begin, duur, van, naar, kleur):
        """Een lijn die van `van` naar `naar` groeit (bijv. een as)."""
        lijn = {"soort": "lijn", "van": Vector(van), "naar": Vector(van), "kleur": kleur}
        self.lijnen.append(lijn)

        def zet(f):
            lijn["naar"] = Vector(van).lerp(Vector(naar), _zacht(f))
        self._actie(begin, duur, zet)

    def kijk_draai(self, begin, duur, graden):
        """Draai het beeld rond de verticale as, zoals rondkijken met de middelste muisknop."""
        basis = {}

        def zet(f):
            rv3d = self.space.region_3d
            basis.setdefault("rot", rv3d.view_rotation.copy())
            draai = Quaternion((0.0, 0.0, 1.0), math.radians(graden) * _zacht(f))
            rv3d.view_rotation = draai @ basis["rot"]
        self._actie(begin, duur, zet)

    def aanzicht(self, begin, duur, naam):
        """Draai het beeld vloeiend naar een aanzicht: voor, zij, boven of schuin."""
        doel = AANZICHTEN[naam].to_quaternion()
        basis = {}

        def zet(f):
            rv3d = self.space.region_3d
            basis.setdefault("rot", rv3d.view_rotation.copy())
            rv3d.view_rotation = basis["rot"].slerp(doel, _zacht(f))
        self._actie(begin, duur, zet)

    def wacht(self, tot):
        self.einde = max(self.einde, tot)

    # --- afspelen --------------------------------------------------------------------------

    def tik(self, tijd):
        """Zet alles op tijdstip `tijd`. Geeft True terug zolang de demo loopt."""
        for begin, duur, functie in self.acties:
            if tijd >= begin:
                functie((tijd - begin) / duur)
        return tijd < self.einde

    def ruim_op(self):
        for naam in self.objecten:
            obj = bpy.data.objects.get(naam)
            if obj is not None:
                data, verzameling = obj.data, bpy.data.curves if obj.type == 'CURVE' else bpy.data.meshes
                bpy.data.objects.remove(obj)
                if data is not None and data.users == 0:
                    verzameling.remove(data)
        self.objecten.clear()
        self.lijnen.clear()
        for naam in self.materialen:
            mat = bpy.data.materials.get(naam)
            if mat is not None and mat.users == 0:
                bpy.data.materials.remove(mat)
        for naam in self.afbeeldingen:
            afbeelding = bpy.data.images.get(naam)
            if afbeelding is not None and afbeelding.users == 0:
                bpy.data.images.remove(afbeelding)
        self.materialen.clear()
        self.afbeeldingen.clear()
        if self.shading is not None:
            self.space.shading.type = self.shading
            self.shading = None


def laad(les, space):
    """Bouw de demo van een hoofdstuk, of None als het hoofdstuk er geen heeft."""
    naam = les.get("demo")
    if not naam:
        return None
    pad = les["_map"] / naam
    spec = importlib.util.spec_from_file_location(f"leerpad_demo_{les['id'].replace('-', '_')}", pad)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    d = Demo(space)
    d.map = les["_map"]
    module.demo(d)
    return d
