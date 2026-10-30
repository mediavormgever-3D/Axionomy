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
from mathutils import Quaternion, Vector

from . import scene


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

    def _obj(self, naam):
        return bpy.data.objects.get(naam)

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
                mesh = obj.data
                bpy.data.objects.remove(obj)
                if mesh is not None and mesh.users == 0:
                    bpy.data.meshes.remove(mesh)
        self.objecten.clear()
        self.lijnen.clear()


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
    module.demo(d)
    return d
