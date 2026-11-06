# SPDX-License-Identifier: GPL-3.0-or-later
"""De motor: verloop van hoofdstukken en stappen, de tik, gebeurtenissen en het vangnet.

Eén keer per tik (10×/s) meet de motor de toestand, controleert hij het predicaat van de
stap en schuift hij de ondertitels door. Een stap is klaar als (D-07, D-29):
- het predicaat waar is,
- er geen modale operator loopt (de student heeft de muis losgelaten; anders gaat een stap
  open midden in een beweging),
- de stap minstens MIN_STAPTIJD loopt (eerst lezen),
- en, als het predicaat al waar was bij het begin van de stap, het tussendoor onwaar is
  geweest (wie het al "goed" heeft staan, moet het toch zelf doen).
"""

import time
from types import SimpleNamespace

import bpy
from bpy.app.handlers import persistent
from bpy_extras import view3d_utils

from .. import NAAM
from ..ui import aanwijzen, eigenschappen, leerpadbalk, ondertitels, viewport
from . import taal
from .taal import T

MELDING_SCENE = "Er klopt iets niet meer in de scene. Klik op Reset stap om deze stap opnieuw te doen."
from . import (ai_feedback, audio, creatief, demo as demomodule, kaart, lesloader, onthulling, predicaten, scene,
               sneltoetsen, ui_register, vangnet, verdieping, voortgang)

TIK = 0.1
MIN_STAPTIJD = 1.5
GOED_DUUR = 1.2
HINT_NA = 25.0
BEWAAR_ELKE = 30.0


def venster():
    windows = bpy.context.window_manager.windows
    return windows[0] if windows else None


class Motor:
    def __init__(self):
        self.register, self.lessen, self.fouten = {}, [], []
        self.leerfasen = []
        self.beeld_sleutels = {}        # wat de Shader Editor en UV Editor het laatst passend toonden
        self.beeld_vanaf = None         # wanneer ze opnieuw passend gezet moeten worden
        self.beeld_te_doen = set()
        self.voortgang = voortgang.nieuw()
        self.les_i = 0
        self.stap_i = 0
        self.modus = "laden"          # laden, demo, stap, goed, vrij, creatief, einde, fout
        self.creatief = creatief.Fase(self)
        self.verdieping = None         # de lopende verdieping (D-74); les en stap wijzen dan daarheen
        self.verdieping_nieuw = []     # wat alleen tijdens die verdieping open staat
        self.verdieping_terug = None   # waar de student vandaan kwam
        self.interface = ui_register.Interface()
        self.omg = predicaten.Omgeving()
        self.stap_begin = 0.0
        self.goed_sinds = 0.0
        self.was_waar_bij_start = False
        self.hint_getoond = False
        self.zinnen, self.zin_i, self.zin_tot = [], -1, 0.0
        self.hint_zinnen = []
        self.melding = None
        self.verberg_tekst = False
        self.demo = None
        self.demo_begin = 0.0
        self.verwacht_laden = None     # "reset" of "terug" als de motor zelf een bestand laadt
        self.laatste_tik = time.monotonic()
        self.laatste_bewaar = time.monotonic()

    # --- hulp ------------------------------------------------------------------------------

    @property
    def les(self):
        if self.verdieping is not None:
            return self.verdieping
        return self.lessen[self.les_i] if self.lessen else None

    @property
    def stap(self):
        les = self.les
        return les["stappen"][self.stap_i] if les and self.stap_i < len(les["stappen"]) else None

    def ontgrendeld(self):
        """In volgorde van ontgrendelen, zodat items in menu's altijd op dezelfde plek staan."""
        ids = list(self.voortgang["ontgrendeld"]) + self.verdieping_nieuw
        if self.modus in ("stap", "goed") and self.stap and self.stap.get("nieuw"):
            ids.append(self.stap["nieuw"])
        return list(dict.fromkeys(ids))

    def nieuw_tot(self, i):
        """Alles wat een student kent bij het begin van hoofdstuk i: de `nieuw` van alle stappen ervoor."""
        ids = [stap["nieuw"] for les in self.lessen[:i] for stap in les["stappen"] if stap.get("nieuw")]
        return list(dict.fromkeys(ids))

    def bewaar(self):
        try:
            voortgang.bewaar(self.voortgang)
        except OSError as fout:
            self.melding = T("Voortgang opslaan lukte niet: {}").format(fout)
        self.laatste_bewaar = time.monotonic()

    def _toon(self, zinnen):
        self.zinnen, self.zin_i, self.zin_tot = list(zinnen), -1, 0.0
        audio.stop()

    # --- interface -------------------------------------------------------------------------

    def pas_ui_toe(self):
        window = venster()
        if window is None:
            return
        tijdelijk_uit = list((self.stap or {}).get("tijdelijk_uit", [])) if self.modus in ("stap", "goed") else []
        tijdelijk_uit += (self.les or {}).get("uit", []) or []  # bijv. Shader Editor weg tijdens UV: meer ruimte
        self.interface = ui_register.bereken(self.register, self.ontgrendeld(), tijdelijk_uit,
                                             self.les.get("_hoofdstuk", self.les["id"]) if self.les else None)
        onthulling.zet_voorkeuren_interface(self.interface)
        for w in bpy.context.window_manager.windows:
            if w.screen.is_temporary:  # bijv. het render-venster (F12): daar valt niets te onthullen
                continue
            onthulling.zet_editors(w, self.interface)
            onthulling.zet_scherm(w, self.interface)
        sneltoetsen.pas_whitelist_toe(self.interface.toetsen)
        leerpadbalk.ververs()

    # --- verloop ---------------------------------------------------------------------------

    def begin(self, window):
        self.voortgang, melding = voortgang.laad()
        taal.zet(self.voortgang.get("taal", "nl"))
        try:
            self.register, self.lessen, self.fouten = lesloader.laad_alles(taal=taal.huidig())
        except Exception as fout:  # kapotte YAML: in beeld melden in plaats van stil falen
            self.fouten = [T("Lessen inlezen mislukt: {}").format(fout)]
        if self.fouten or not self.lessen:
            self.modus = "fout"
            self._toon([T("Er zit een fout in de lessen; vraag je docent om hulp.")] + self.fouten[:5])
            self.pas_ui_toe()
            return
        self.leerfasen = lesloader.laad_leerfasen()
        self.melding = T(melding) if melding else None
        huidig = self.voortgang["huidig"]
        ids = [les["id"] for les in self.lessen]
        if huidig.get("hoofdstuk") in ids:
            i = ids.index(huidig["hoofdstuk"])
            stap = min(int(huidig.get("stap", 0)), len(self.lessen[i]["stappen"]) - 1)
        else:
            i, stap = 0, 0
        al_begonnen = self.lessen[i]["id"] in self.voortgang["hoofdstukken"]
        self.start_hoofdstuk(i, stap, met_demo=not al_begonnen)
        if not self.voortgang.get("naam"):
            leerpadbalk.vraag_naam(window)

    def naar_object_mode(self, window):
        """Terug naar Object Mode, vóór de motor objecten weggooit of vervangt (in Edit Mode is dat riskant)."""
        actief = window.view_layer.objects.active if window else None
        if actief is not None and actief.mode != 'OBJECT':
            area, region, _ = onthulling.viewport(window)
            with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
                bpy.ops.object.mode_set(mode='OBJECT')

    def start_hoofdstuk(self, i, stap=0, met_demo=True):
        window = venster()
        self.stop_demo()
        self.creatief.wis()
        self.naar_object_mode(window)
        self.verdieping, self.verdieping_nieuw, self.verdieping_terug = None, [], None
        self.les_i = i
        self.stap_i = stap
        self.beeld_sleutels = {}
        les = self.les
        voortgang.hoofdstuk(self.voortgang, les["id"])
        self.voortgang["huidig"] = {"hoofdstuk": les["id"], "stap": stap}
        area, _, space = onthulling.viewport(window)
        with bpy.context.temp_override(window=window, screen=window.screen):
            scene.bouw_beginscene(les)
        scene.zet_render(window.scene, les.get("render"))
        scene.kopieer_textures(les)
        if area is not None:
            # Elk hoofdstuk begint met het gewone selectiegereedschap: met bijv. Scale actief tekent
            # Blender de Move gizmo niet (de tool heeft dan een eigen gizmo).
            with bpy.context.temp_override(window=window, screen=window.screen, area=area):
                bpy.ops.wm.tool_set_by_id(name="builtin.select_box", space_type='VIEW_3D')
        if space is not None:
            vangnet.zet_beginbeeld(space, les)
            # Elk hoofdstuk begint in Solid, tenzij het iets anders vraagt: in Solid toont Blender
            # de Viewport Display-kleur, niet de Base Color, dus materiaalhoofdstukken kiezen MATERIAL.
            space.shading.type = les.get("weergave", "SOLID")
        scene.na_opbouw(window, f"{NAAM}: begin {les['id']}")
        if met_demo and les.get("demo") and stap == 0:
            self.start_demo()
        else:
            self.start_stap(stap)

    def start_stap(self, j, momentopname=True):
        window = venster()
        self.stap_i = j
        stap = self.stap
        self.modus = "stap"
        if self.verdieping is not None:  # de leerlijn blijft waar hij was, en wat nieuw is blijft tijdelijk
            if stap.get("nieuw"):
                self.verdieping_nieuw.append(stap["nieuw"])
        else:
            self.voortgang["huidig"] = {"hoofdstuk": self.les["id"], "stap": j}
            if stap.get("nieuw"):
                voortgang.ontgrendel(self.voortgang, [stap["nieuw"]])
        self.bewaar()
        if stap.get("nieuwe_scene") and window is not None and momentopname:
            self.naar_object_mode(window)
            # Bijv. een eindopdracht met een verse kubus; niet na Reset stap (dan komt de momentopname).
            with bpy.context.temp_override(window=window, screen=window.screen):
                if stap["nieuwe_scene"] == "leeg":  # bijv. een fase-project: vanaf een lege wereld
                    scene.maak_leeg(instellingen_terug=False)
                else:
                    scene.bouw_beginscene(self.les, instellingen_terug=False, erbij=stap.get("scene_erbij"))
            scene.na_opbouw(window, f"{NAAM}: nieuwe scene")
        self.pas_ui_toe()
        if stap.get("beginbeeld") and window is not None:  # bijv. een eindopdracht begint met overzicht
            _, _, space = onthulling.viewport(window)
            if space is not None:
                vangnet.zet_beginbeeld(space, self.les)
        self.omg = predicaten.Omgeving()
        self.stap_begin = time.monotonic()
        # Meteen meten, vóór de student iets kan doen: een snelle klik telt anders als "al waar".
        self.was_waar_bij_start = (self._meet(window, begin=True) and not stap.get("mag_al_waar", False)
                                   and predicaten.evalueer(stap["klaar_als"], self.omg))
        self.hint_getoond = False
        self.hint_zinnen = []
        self.melding = None
        self._toon(lesloader.zinnen(self.les, stap["tekst"]))
        if momentopname and window is not None:
            try:
                vangnet.bewaar_momentopname(window)
            except RuntimeError as fout:
                print(f"{NAAM}: momentopname mislukt: {fout}")

    def stap_gelukt(self):
        les, stap = self.les, self.stap
        voortgang.markeer_stap(self.voortgang, les["id"], stap["id"])
        if stap.get("soort") == "eindopdracht":
            window = venster()
            area, _, _ = onthulling.viewport(window)
            self.verberg_tekst = True
            try:
                kaart.maak_eindbeeld(window, area, les["id"])
            except RuntimeError as fout:
                print(f"{NAAM}: eindbeeld mislukt: {fout}")
            finally:
                self.verberg_tekst = False
        self.bewaar()
        self.modus = "goed"
        self.goed_sinds = time.monotonic()
        leerpadbalk.ververs()

    def volgende(self):
        if self.stap_i + 1 < len(self.les["stappen"]):
            self.start_stap(self.stap_i + 1)
        elif self.verdieping is not None:
            self.verdieping_klaar()
        else:
            self.hoofdstuk_klaar()

    def hoofdstuk_klaar(self):
        les = self.les
        voortgang.markeer_klaar(self.voortgang, les["id"])
        self.bewaar()
        if self.creatief.kan(les):  # het hoofdstuk is al af: de creatieve opdracht houdt niets tegen (D-70)
            self.creatief.start()
        else:
            self.naar_volgend_hoofdstuk()

    def naar_volgend_hoofdstuk(self):
        self.maak_kaart(open_map=True)
        if self.les_i + 1 < len(self.lessen):
            self.start_hoofdstuk(self.les_i + 1)
        else:
            self.modus = "einde"
            self._toon([T("Je hebt alle hoofdstukken gedaan. Knap werk!"),
                        T("Je voortgangskaart staat in je map Afbeeldingen.")])
            leerpadbalk.ververs()

    def maak_kaart(self, open_map=False):
        try:
            pad = kaart.maak(self.voortgang, self.lessen, self.les)
        except Exception as fout:
            self.melding = T("Voortgangskaart maken lukte niet: {}").format(fout)
            return None
        if open_map:
            from .. import platform
            platform.open_map(pad.parent)
        return pad

    # --- verdieping (D-74) ------------------------------------------------------------------

    def verdieping_hoofdstukken(self):
        """De hoofdstukken waar de student aan begonnen is en die een verdieping hebben."""
        return [les for les in self.lessen if les.get("_verdiepingen") and les["id"] in self.voortgang["hoofdstukken"]]

    def _verdieping_pad(self):
        return vangnet.momentopname_pad().with_name("verdieping-terug.blend")

    def _stop_afspelen(self, window):
        if window.screen.is_animation_playing:
            with bpy.context.temp_override(window=window, screen=window.screen):
                bpy.ops.screen.animation_cancel(restore_frame=False)

    def start_verdieping(self, v_id):
        window = venster()
        i = next((i for i, les in enumerate(self.lessen) for x in les.get("_verdiepingen") or [] if x["id"] == v_id), None)
        if i is None or window is None or self.verdieping is not None or self.modus not in ("stap", "goed", "creatief"):
            return
        v = next(x for x in self.lessen[i]["_verdiepingen"] if x["id"] == v_id)
        self._stop_afspelen(window)
        self.naar_object_mode(window)
        with bpy.context.temp_override(window=window, screen=window.screen):
            bpy.ops.wm.save_as_mainfile(filepath=str(self._verdieping_pad()), copy=True, check_existing=False)
        self.verdieping_terug = {"modus": self.modus, "stap": self.stap_i, "omg": self.omg, "les_i": self.les_i}
        self.creatief.stop_ronde()
        # Alles uit dat hoofdstuk staat tijdelijk open: de student kan hier ook later of vanuit een ander hoofdstuk komen.
        self.verdieping, self.verdieping_nieuw, self.stap_i, self.les_i = v, self.nieuw_tot(i + 1), 0, i
        self.melding, self.hint_zinnen = None, []
        with bpy.context.temp_override(window=window, screen=window.screen):
            scene.bouw_beginscene(v)
            verdieping.bouw_voorbeeld(v)
        scene.zet_render(window.scene, v.get("render"))
        _, _, space = onthulling.viewport(window)
        if space is not None:
            vangnet.zet_beginbeeld(space, v)
            space.shading.type = v.get("weergave", "SOLID")
        scene.na_opbouw(window, f"{NAAM}: verdieping")
        voortgang.hoofdstuk(self.voortgang, v["id"])
        self.start_stap(0)

    def verdieping_klaar(self):
        voortgang.markeer_klaar(self.voortgang, self.verdieping["id"])
        self.bewaar()
        self.modus = "vrij"  # de student mag nog rondkijken en proberen; terug gaat met de knop
        self._toon([T("Deze verdieping is klaar. Probeer gerust nog iets uit in deze scene."), T("Klik op Terug naar leerpad als je verder wilt.")])
        self.hint_zinnen, self.melding = [], None
        leerpadbalk.ververs()

    def stop_verdieping(self):
        """Terug naar waar de student was, met diens eigen scene. Alleen vanuit een knop: dit laadt een bestand."""
        window = venster()
        self._stop_afspelen(window)
        self.naar_object_mode(window)
        self.verdieping, self.verdieping_nieuw = None, []
        self.stap_i, self.les_i = self.verdieping_terug["stap"], self.verdieping_terug["les_i"]
        pad = self._verdieping_pad()
        if pad.exists():
            self.verwacht_laden = "uit_verdieping"
            with bpy.context.temp_override(window=window, screen=window.screen):
                bpy.ops.wm.open_mainfile(filepath=str(pad), load_ui=False)
        else:
            self._na_verdieping()

    def _na_verdieping(self):
        terug, self.verdieping_terug = self.verdieping_terug, None
        if terug["modus"] == "creatief":
            self.modus = "creatief"
            self.omg = terug["omg"]
            self.pas_ui_toe()
            self.creatief.herhaal()
        else:
            self.start_stap(self.stap_i)
        leerpadbalk.ververs()

    # --- demo ------------------------------------------------------------------------------

    def start_demo(self):
        window = venster()
        self.stop_demo()  # bijv. Herhaal tijdens de demo: anders blijven de oude demo-objecten staan
        _, _, space = onthulling.viewport(window)
        try:
            with bpy.context.temp_override(window=window, screen=window.screen):
                self.demo = demomodule.laad(self.les, space)
        except Exception as fout:
            print(f"{NAAM}: demo laden mislukt: {fout}")
            self.demo = None
        if self.demo is None:
            self.start_stap(0)
            return
        # De demo speelt op een leeg toneel: de beginscene staat vaak op dezelfde plek (dubbele
        # objecten). Lampen, camera's en het decor (bijv. de vloer) blijven. Na de demo bouwt
        # einde_demo de beginscene opnieuw op.
        eigen = set(self.demo.objecten) | set(self.demo.decor)
        for obj in window.scene.objects:
            if obj.name not in eigen and obj.type not in {'LIGHT', 'CAMERA'}:
                obj.hide_set(True, view_layer=window.view_layer)
        self.modus = "demo"
        self.pas_ui_toe()
        self.demo_begin = time.monotonic()
        zinnen = lesloader.zinnen(self.les, "demo")
        self.demo.wacht(sum(audio.duur(self.les, z) for z in zinnen) + 0.5)
        self._toon(zinnen)
        leerpadbalk.start_demo_esc(window)

    def stop_demo(self):
        if self.demo is not None:
            self.demo.ruim_op()
            self.demo = None
            audio.stop()

    def einde_demo(self):
        window = venster()
        self.stop_demo()
        _, _, space = onthulling.viewport(window)
        with bpy.context.temp_override(window=window, screen=window.screen):
            scene.bouw_beginscene(self.les)
        if space is not None:
            vangnet.zet_beginbeeld(space, self.les)
        scene.na_opbouw(window, f"{NAAM}: na demo")
        self.start_stap(0)

    # --- meten -----------------------------------------------------------------------------

    def _meet(self, window, begin=False):
        if window is None:
            return False
        area, region, space = onthulling.viewport(window)
        if space is None:
            return False
        rv3d = space.region_3d
        omg = self.omg
        omg.kijk = predicaten.Kijk.van(rv3d)
        omg.objecten = {obj.name: obj for obj in window.scene.objects}
        omg.modaal = {op.bl_idname for op in window.modal_operators if not op.bl_idname.startswith("LEERPAD_OT")}
        omg.scene = window.scene
        omg.space = space
        omg._mesh = {}
        actief_obj = window.view_layer.objects.active
        omg.modus = actief_obj.mode if actief_obj is not None else "OBJECT"
        onthulling.zet_context_gizmo(space, self.interface, omg.modus)
        omg.selectiemodus = tuple(window.scene.tool_settings.mesh_select_mode)
        omg.properties_tab = next((a.spaces.active.context for a in window.screen.areas if a.type == 'PROPERTIES'), "")
        omg.stap_begin = self.stap_begin
        omg.speelt = window.screen.is_animation_playing
        omg.view_layer = window.view_layer
        omg.actief = window.view_layer.objects.active.name if window.view_layer.objects.active else ""
        tool = window.workspace.tools.from_space_view3d_mode('OBJECT', create=False)
        omg.gereedschap = tool.idname if tool else ""
        omg.projecteer = lambda punt: view3d_utils.location_3d_to_region_2d(region, rv3d, punt)
        omg.regiogrootte = (max(1, region.width), max(1, region.height))
        omg.node_beeld = onthulling.node_beeld(window)
        omg.uv_beeld = onthulling.uv_beeld(window)
        if begin:
            omg.start_node_beeld = omg.node_beeld
            omg.start_uv_beeld = omg.uv_beeld
            omg.start_uv = {naam: predicaten.uv_coordinaten(obj) for naam, obj in omg.objecten.items()}
            omg.start_nodes = {naam: predicaten.node_toestand(obj) for naam, obj in omg.objecten.items()
                               if getattr(obj, "active_material", None) is not None}
            omg.start_kijk = omg.kijk
            omg.start_kwast = predicaten.kwast_stand(omg.scene)
            omg.start_curve = {naam: predicaten.curve_coordinaten(obj) for naam, obj in omg.objecten.items()
                               if obj.type == 'CURVE'}
            omg.start_plek = {naam: obj.location.copy() for naam, obj in omg.objecten.items()}
            omg.start_rotatie = {naam: obj.matrix_world.to_quaternion() for naam, obj in omg.objecten.items()}
            omg.start_schaal = {naam: obj.scale.copy() for naam, obj in omg.objecten.items()}
            # Alleen naam en type bewaren: na Ctrl+Z of Reset stap bestaan de objecten zelf niet meer.
            omg.start_objecten = {naam: SimpleNamespace(name=naam, type=obj.type) for naam, obj in omg.objecten.items()}
            for naam, obj in omg.objecten.items():
                gegevens = predicaten.mesh_gegevens(obj)
                if gegevens is not None:
                    omg.start_vertices[naam] = gegevens["co"]
                    omg.start_mesh_aantal[naam] = gegevens["aantal"]
        return True

    def gebeurtenis(self, naam):
        self.omg.gebeurtenissen.add(naam)

    # --- de tik ----------------------------------------------------------------------------

    def tik(self):
        nu = time.monotonic()
        dt, self.laatste_tik = nu - self.laatste_tik, nu
        window = venster()
        if window is None or self.modus == "laden":
            return

        # Ondertitels doorschuiven: één zin tegelijk, zo lang als de stem (of leestijd) duurt.
        if self.zin_i + 1 < len(self.zinnen) and nu >= self.zin_tot:
            self.zin_i += 1
            zin = self.zinnen[self.zin_i]
            if self.les:
                audio.speel(self.les, zin)
            self.zin_tot = nu + (audio.duur(self.les, zin) if self.les else audio.leesduur(zin))

        if self.modus == "demo" and self.demo is not None:
            if not self.demo.tik(nu - self.demo_begin):
                self.einde_demo()
        elif self.modus == "stap":
            self._tik_stap(window, nu, dt)
        elif self.modus == "creatief":
            self.creatief.tik()
        elif self.modus == "goed":
            # Niet midden in een operator: de volgende stap meet de mesh (D-62).
            if nu - self.goed_sinds >= GOED_DUUR and not self._loopt_operator(window):
                self.volgende()

        if self.modus in ("stap", "goed", "vrij") and self.les:
            h = voortgang.hoofdstuk(self.voortgang, self.les["id"])
            h["seconden"] = h.get("seconden", 0.0) + min(dt, 1.0)
            if nu - self.laatste_bewaar >= BEWAAR_ELKE:
                self.bewaar()

        ai_feedback.ruim_op()
        area, _, _ = onthulling.viewport(window)
        if area is not None:
            area.tag_redraw()
        self._pas_beeld_aan(window, nu)

    def _loopt_operator(self, window):
        return any(not op.bl_idname.startswith("LEERPAD_OT") for op in window.modal_operators)

    def _pas_beeld_aan(self, window, nu):
        """Een ander materiaal of object gekozen: laat Shader Editor en UV Editor alles passend zien.

        Niet meteen: nodes hebben pas een maat als ze getekend zijn, en na een splitsing kloppen de
        maten van de editor nog niet. Een student die zelf zoomt, houdt die zoom tot de keuze verandert.
        """
        if self._loopt_operator(window):
            return
        actief = window.view_layer.objects.active
        mat = getattr(actief, "active_material", None)
        groep = next((m.node_group.name for m in getattr(actief, "modifiers", ()) if m.type == 'NODES' and m.node_group), None)
        sleutels = {"shader": (mat.name if mat else None, groep),
                    "uv": (actief.name, actief.mode) if actief else None}
        if sleutels != self.beeld_sleutels:
            veranderd = {k for k, v in sleutels.items() if v != self.beeld_sleutels.get(k)}
            self.beeld_sleutels = sleutels
            self.beeld_te_doen |= veranderd
            self.beeld_vanaf = nu + 0.3
        if self.beeld_vanaf is not None and nu >= self.beeld_vanaf:
            onthulling.beeld_passend(window, self.beeld_te_doen)
            self.beeld_te_doen, self.beeld_vanaf = set(), None

    def _tik_stap(self, window, nu, dt):
        stap = self.stap
        if not self._meet(window):
            return
        # Tijdens bijv. G in Edit Mode de mesh niet lezen (D-62): Python-toegang tot een bmesh voegt een
        # hulplaag toe, waardoor Blender de gegevens verplaatst waar de lopende operator nog naar wijst.
        # Dat gaf een crash bij G in de UV Editor. Afronden gebeurt toch pas als de operator klaar is.
        if self.omg.modaal and self.omg.modus != "OBJECT":
            return
        vereist = stap.get("vereist_scene")
        if vereist and not predicaten.evalueer(vereist, self.omg):
            self.melding = T(MELDING_SCENE)
            return
        if self.melding == T(MELDING_SCENE):
            self.melding = None

        waar = predicaten.evalueer(stap["klaar_als"], self.omg)
        if self.was_waar_bij_start and not waar:
            self.was_waar_bij_start = False

        if (waar and not self.was_waar_bij_start and not self.omg.modaal
                and nu - self.stap_begin >= MIN_STAPTIJD):
            self.stap_gelukt()
            return

        hint = stap.get("hint")
        if hint and not self.hint_getoond and nu - self.stap_begin >= hint.get("na_seconden", HINT_NA):
            self.toon_hint(geteld=False)

    # --- vangnet (aangeroepen door de knoppen in de leerpadbalk) ----------------------------

    def toon_hint(self, geteld=True):
        stap = self.stap
        if not stap:
            return
        hint = stap.get("hint")
        zinnen = lesloader.zinnen(self.les, hint["tekst"]) if hint else []
        if not zinnen:
            zinnen = lesloader.opdracht(self.les, stap["tekst"]) or lesloader.zinnen(self.les, stap["tekst"])[-1:]
        self.hint_zinnen = zinnen
        self.hint_getoond = True
        if geteld:
            voortgang.hoofdstuk(self.voortgang, self.les["id"])["hints"] += 1
        if zinnen:
            audio.speel(self.les, zinnen[0])

    def herhaal(self):
        if self.modus == "stap":
            self._toon(lesloader.zinnen(self.les, self.stap["tekst"]))
        elif self.modus == "demo":
            self.start_demo()
        elif self.modus == "creatief":
            self.creatief.herhaal()

    def creatieve_tip(self):
        self.creatief.geef_tip()

    def creatief_verder(self):
        if self.modus == "creatief":
            self.creatief.verder()

    def reset_stap(self):
        window = venster()
        if self.modus not in ("stap", "goed"):
            return
        self.verwacht_laden = "reset"
        if not vangnet.laad_momentopname(window):
            self.verwacht_laden = None
            if self.verdieping is not None:
                self.start_stap(self.stap_i)
            else:
                self.start_hoofdstuk(self.les_i, self.stap_i, met_demo=False)

    def vorig_hoofdstuk(self):
        if self.les_i > 0:
            self.start_hoofdstuk(self.les_i - 1, 0, met_demo=False)

    def ga_naar(self, les_id, stap_id=None):
        ids = [les["id"] for les in self.lessen]
        if les_id not in ids:
            return
        i = ids.index(les_id)
        stap_ids = [s["id"] for s in self.lessen[i]["stappen"]]
        j = stap_ids.index(stap_id) if stap_id in stap_ids else 0
        self.start_hoofdstuk(i, j, met_demo=False)

    def kies_taal(self, nieuw):
        """Andere taal (D-63): lessen opnieuw inlezen en de huidige tekst opnieuw tonen.

        Heeft het hoofdstuk vertaalde objectnamen (bijv. Doos/Box), dan past de scene niet meer bij de
        controles en begint het hoofdstuk opnieuw. Anders blijft alles gewoon staan.
        """
        if nieuw == taal.huidig() or nieuw not in taal.TALEN:
            return
        herbouw = bool(self.les and self.les.get("_namen_vertaald"))
        taal.zet(nieuw)
        self.voortgang["taal"] = nieuw
        self.bewaar()
        self.lessen = lesloader.laad_lessen(taal=nieuw)
        if self.verdieping is not None:
            self.verdieping = next(x for x in self.lessen[self.les_i]["_verdiepingen"] if x["id"] == self.verdieping["id"])
        herbouw = herbouw or bool(self.les and self.les.get("_namen_vertaald"))
        audio.stop()
        if herbouw:
            self.start_hoofdstuk(self.les_i, 0, met_demo=False)
        elif self.modus in ("stap", "goed") and self.stap:
            self.hint_zinnen = []
            self._toon(lesloader.zinnen(self.les, self.stap["tekst"]))
        elif self.modus == "demo":
            self._toon(lesloader.zinnen(self.les, "demo"))
        elif self.modus == "vrij":
            self._toon([T("Vrij spelen: probeer alles uit wat je tot nu toe hebt geleerd."),
                        T("Klik op Terug naar leerpad als je verder wilt.")])
        elif self.modus == "creatief":
            self.creatief.herhaal()
        leerpadbalk.ververs()

    def spring_naar(self, les_id):
        """De knop Hoofdstukken (D-61): precies de interface die bij dat hoofdstuk hoort, vooruit én terug."""
        ids = [les["id"] for les in self.lessen]
        if les_id not in ids:
            return
        i = ids.index(les_id)
        window = venster()
        if window is not None and window.screen.is_animation_playing:
            with bpy.context.temp_override(window=window, screen=window.screen):
                bpy.ops.screen.animation_cancel(restore_frame=False)
        al_begonnen = les_id in self.voortgang["hoofdstukken"]
        self.voortgang["ontgrendeld"] = self.nieuw_tot(i)
        self.start_hoofdstuk(i, 0, met_demo=not al_begonnen)

    def beginbeeld(self):
        window = venster()
        _, _, space = onthulling.viewport(window)
        if space is not None:
            vangnet.zet_beginbeeld(space, self.les)
        self.gebeurtenis("leerpadknop:beginbeeld")

    def verder(self):
        self.gebeurtenis("knop:verder")

    def demo_overslaan(self):
        if self.modus == "demo":
            self.einde_demo()

    def bekijk_demo(self):
        if self.les and self.les.get("demo") and self.modus in ("stap", "goed"):
            self.start_demo()

    def vrij_spelen(self):
        window = venster()
        if self.modus not in ("stap", "goed"):
            return
        pad = vangnet.momentopname_pad().with_name("vrij-terug.blend")
        self.naar_object_mode(window)
        with bpy.context.temp_override(window=window, screen=window.screen):
            bpy.ops.wm.save_as_mainfile(filepath=str(pad), copy=True, check_existing=False)
            scene.bouw_beginscene(self.les)
        scene.na_opbouw(window, f"{NAAM}: vrij spelen")
        self.modus = "vrij"
        self.pas_ui_toe()
        self._toon([T("Vrij spelen: probeer alles uit wat je tot nu toe hebt geleerd."),
                    T("Klik op Terug naar leerpad als je verder wilt.")])
        self.hint_zinnen, self.melding = [], None
        leerpadbalk.ververs()

    def terug_naar_leerpad(self):
        if self.verdieping is not None:
            self.stop_verdieping()
            return
        window = venster()
        pad = vangnet.momentopname_pad().with_name("vrij-terug.blend")
        self.verwacht_laden = "terug"
        if pad.exists():
            with bpy.context.temp_override(window=window, screen=window.screen):
                bpy.ops.wm.open_mainfile(filepath=str(pad), load_ui=False)
        else:
            self.verwacht_laden = None
            self.start_hoofdstuk(self.les_i, self.stap_i, met_demo=False)

    def na_laden(self):
        """Na het laden van een bestand: interface opnieuw dichtzetten en de stap opnieuw meten."""
        reden, self.verwacht_laden = self.verwacht_laden, None
        if self.modus in ("laden", "fout"):
            return
        if reden == "uit_verdieping":
            self._na_verdieping()
            return
        if self.modus == "creatief":  # de student opende zijn eigen bestand: de interface moet weer dicht
            self.pas_ui_toe()
            return
        self.stop_demo()
        if reden == "reset":
            voortgang.hoofdstuk(self.voortgang, self.les["id"])["resets"] += 1
        self.start_stap(self.stap_i, momentopname=reden is None)

    def weergave(self):
        """Wat ui/ondertitels tekent."""
        les, stap = self.les, self.stap
        kop = NAAM
        if self.verdieping is not None:
            kop = f"H{les['nummer']:02d} " + T("Verdieping") + f": {les['titel']}"
            if self.modus in ("stap", "goed"):
                kop += T(" · stap {} van {}").format(self.stap_i + 1, len(les["stappen"]))
        elif les and self.modus in ("stap", "goed"):
            kop = f"H{les['nummer']:02d} {les['titel']}" + T(" · stap {} van {}").format(self.stap_i + 1, len(les["stappen"]))
        elif les and self.modus == "demo":
            kop = f"H{les['nummer']:02d} {les['titel']} · demo"
        elif self.modus == "vrij":
            kop = T("Vrij spelen")
        elif les and self.modus == "creatief":
            kop = f"H{les['nummer']:02d} {les['titel']} · " + T("creatieve opdracht")
        return {
            "verberg": self.verberg_tekst,
            "kop": kop,
            "zinnen": self.zinnen[: self.zin_i + 1],
            "huidig": self.zin_i,
            "hint": self.hint_zinnen,
            # De hoe-zinnen: wat de student moet doen. Die krijgen in de ondertitel een eigen kleur (issue #3).
            "opdracht": set(lesloader.opdracht(les, stap["tekst"])) if les and stap and self.modus in ("stap", "goed") else set(),
            "melding": self.melding,
            "goed": self.modus == "goed",
            "creatief": self.creatief.weergave() if self.modus == "creatief" else None,
        }

    def markeringen(self):
        """Wat ui/aanwijzen in 3D tekent."""
        uit = []
        if self.modus == "demo" and self.demo is not None:
            return list(self.demo.lijnen)
        if self.modus not in ("stap", "goed") or not self.stap:
            return uit
        wijs = self.stap.get("aanwijzen") or {}
        bekeken = self.omg.geheugen.get("bekeken", set())
        if "punt" in wijs:
            uit.append({"soort": "punt", "plek": wijs["punt"], "bekeken": False})
        for i, punt in enumerate(wijs.get("punten", []) or []):
            uit.append({"soort": "punt", "plek": punt, "bekeken": i in bekeken})
        if "doos" in wijs:
            doos = {"soort": "doos", **wijs["doos"]}
            obj = bpy.data.objects.get(doos.get("object", ""))  # niet uit omg: dat kan net weggegooid zijn
            if obj is not None:  # de doos volgt het object (bijv. de plank in H05)
                doos["midden"] = tuple(obj.location)
            uit.append(doos)
        return uit


M = Motor()


# --- registratie --------------------------------------------------------------------------

def _tik():
    try:
        M.tik()
    except Exception as fout:  # de tik mag nooit stoppen; fout in de console en doorgaan
        import traceback
        traceback.print_exc()
        M.melding = T("Interne fout: {}").format(fout)
    return TIK


def _start():
    wm = bpy.context.window_manager
    if not wm.windows:
        return 0.1
    for window in wm.windows:
        onthulling.maak_layout(window)
    M.begin(wm.windows[0])
    return None


@persistent
def _na_laden(_dummy):
    if M.modus == "laden":
        return
    bpy.app.timers.register(M.na_laden, first_interval=0.0)


@persistent
def _na_undo(_dummy):
    M.gebeurtenis("undo")


_render_frames = []


@persistent
def _render_begin(_scene, _depsgraph=None):
    _render_frames.clear()


@persistent
def _render_frame(scene, _depsgraph=None):
    _render_frames.append(scene.frame_current)


@persistent
def _render_klaar(_scene, _depsgraph=None):
    """Een render is af (F12). Meer dan één frame: een animatie (Ctrl+F12)."""
    M.gebeurtenis("render")
    if len(set(_render_frames)) > 1:
        M.gebeurtenis("render_animatie")


def register():
    onthulling.zet_voorkeuren()
    leerpadbalk.register()
    viewport.register()
    eigenschappen.register()
    ondertitels.register()
    aanwijzen.register()
    bpy.app.handlers.load_post.append(_na_laden)
    bpy.app.handlers.undo_post.append(_na_undo)
    bpy.app.handlers.render_init.append(_render_begin)
    bpy.app.handlers.render_post.append(_render_frame)
    bpy.app.handlers.render_complete.append(_render_klaar)
    if not bpy.app.timers.is_registered(_tik):
        bpy.app.timers.register(_tik, first_interval=TIK, persistent=True)
    if not bpy.app.timers.is_registered(_start):
        bpy.app.timers.register(_start, first_interval=0.0)


def unregister():
    for lijst, functie in ((bpy.app.handlers.load_post, _na_laden), (bpy.app.handlers.undo_post, _na_undo),
                           (bpy.app.handlers.render_init, _render_begin), (bpy.app.handlers.render_post, _render_frame),
                           (bpy.app.handlers.render_complete, _render_klaar)):
        if functie in lijst:
            lijst.remove(functie)
    for functie in (_tik, _start):
        if bpy.app.timers.is_registered(functie):
            bpy.app.timers.unregister(functie)
    M.stop_demo()
    ai_feedback.stop()
    sneltoetsen.herstel()
    aanwijzen.unregister()
    ondertitels.unregister()
    eigenschappen.unregister()
    viewport.unregister()
    leerpadbalk.unregister()
