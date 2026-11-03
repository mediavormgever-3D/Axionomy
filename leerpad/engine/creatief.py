# SPDX-License-Identifier: GPL-3.0-or-later
"""De creatieve opdracht aan het eind van een hoofdstuk (D-70): zelf iets maken en om een tip vragen.

Alleen formatief. Het hoofdstuk is al afgerond voordat dit begint, de student kan altijd verder, en een
tip komt niet op de voortgangskaart of in de voortgang. Eerst kijkt de motor naar de scene; als daar
niets aan ontbreekt en het AI-pakket er is, kijkt een klein model naar het beeld. De tips schreef een
mens en staan in de teksten van het hoofdstuk, dus ze hebben ook een vertaling en kunnen ingesproken worden.
"""

import os
import re
import time

import bpy
from mathutils import Vector

from .. import NAAM, platform
from ..ui import leerpadbalk
from . import ai_feedback, audio, creatief_data, lesloader, onthulling, predicaten, scene as scenemodule, vangnet
from .taal import T

MAG_OVERSLAAN = os.environ.get("LEERPAD_GEEN_CREATIEF")  # de scenariotests van de hoofdstukken slaan dit over
KADER = 1.15  # afstand van het beeld als factor van de maat van het werk


# --- controles op de scene -------------------------------------------------------------------

def _meshes(omg):
    return [o for o in omg.objecten.values() if o.type == 'MESH' and not o.hide_get()]


def _principled(obj):
    mat = getattr(obj, "active_material", None)
    boom = mat.node_tree if mat is not None else None
    if boom is None:
        return None
    return next((n for n in boom.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)


def _kleur_van(obj):
    node = _principled(obj)
    socket = node.inputs.get("Base Color") if node is not None else None
    return tuple(socket.default_value[:3]) if socket is not None and not socket.is_linked else None


def _objecten(arg, omg):
    n = sum("soort" not in arg or o.type == arg["soort"] for o in omg.objecten.values())
    return n >= arg.get("minimaal", 0) and n <= arg.get("maximaal", 10 ** 9)


def _nieuwe_objecten(arg, omg):
    nu = sum("soort" not in arg or o.type == arg["soort"] for o in omg.objecten.values())
    begin = sum("soort" not in arg or o.type == arg["soort"] for o in omg.start_objecten.values())
    return nu - begin >= arg["minimaal"]


def _verspreid(arg, omg):
    plekken = [o.matrix_world.translation for o in _meshes(omg)]
    return any((a - b).length >= arg["minimaal"] for i, a in enumerate(plekken) for b in plekken[i + 1:])


def _hoogte(arg, omg):
    return predicaten.hoogste_punt(arg, omg)


def _kleuren(arg, omg):
    """Hoeveel duidelijk verschillende kleuren staan er, naast het standaardgrijs?"""
    gevonden = []
    for obj in _meshes(omg):
        kleur = _kleur_van(obj)
        if kleur is None or max(abs(c - 0.8) for c in kleur) < 0.05:
            continue
        if all(max(abs(a - b) for a, b in zip(kleur, ander)) >= 0.15 for ander in gevonden):
            gevonden.append(kleur)
    return len(gevonden) >= arg["minimaal"]


def _materialen(arg, omg):
    return len({o.active_material.name for o in _meshes(omg) if o.active_material is not None}) >= arg["minimaal"]


def _glans_verschilt(arg, omg):
    waarden = []
    for obj in _meshes(omg):
        node = _principled(obj)
        socket = node.inputs.get("Roughness") if node is not None else None
        if socket is not None and not socket.is_linked:
            waarden.append(socket.default_value)
    return bool(waarden) and max(waarden) - min(waarden) >= arg.get("minimaal", 0.3)


def _metaal(arg, omg):
    for obj in _meshes(omg):
        node = _principled(obj)
        socket = node.inputs.get("Metallic") if node is not None else None
        if socket is not None and (socket.is_linked or socket.default_value >= 0.5):
            return True
    return False


def _afbeelding_op_object(arg, omg):
    n = 0
    for obj in _meshes(omg):
        mat = obj.active_material
        boom = mat.node_tree if mat is not None else None
        if boom is not None and any(k.bl_idname == "ShaderNodeTexImage" and k.image is not None and any(u.is_linked for u in k.outputs)
                                    for k in boom.nodes):
            n += 1
    return n >= arg.get("minimaal", 1)


def _nodes(arg, omg):
    n = 0
    for obj in _meshes(omg):
        mat = obj.active_material
        boom = mat.node_tree if mat is not None else None
        if boom is not None:
            n += sum(k.bl_idname == arg["soort"] and any(u.is_linked for u in k.outputs) for k in boom.nodes)
    return n >= arg.get("minimaal", 1)


def _gedraaid_object(arg, omg):
    return sum(any(abs(h) > 0.03 for h in o.rotation_euler) for o in _meshes(omg)) >= arg.get("minimaal", 1)


def _geschaald_object(arg, omg):
    return sum(any(abs(s - 1) > 0.03 for s in o.scale) for o in _meshes(omg)) >= arg.get("minimaal", 1)


def _verschillende_groottes(arg, omg):
    maten = [max(o.dimensions) for o in _meshes(omg) if max(o.dimensions) > 0]
    return len(maten) >= 2 and max(maten) / min(maten) >= arg.get("minimaal", 1.3)


def _kinderen(arg, omg):
    return sum(o.parent is not None for o in omg.objecten.values()) >= arg.get("minimaal", 1)


def _collecties(arg, omg):
    return len([c for c in omg.scene.collection.children if len(c.objects)]) >= arg.get("minimaal", 1)


def _bewerkt(arg, omg):
    """Er is een mesh met meer punten dan een vers basisvorm-blok: er is dus echt gemodelleerd."""
    grens = arg.get("minimaal_vertices", 9)
    for obj in _meshes(omg):
        if obj.mode == 'EDIT':
            obj.update_from_editmode()
        if len(obj.data.vertices) >= grens:
            return True
    return False


def _gladde_objecten(arg, omg):
    return sum(bool(o.data.polygons) and all(p.use_smooth for p in o.data.polygons) for o in _meshes(omg) if o.mode != 'EDIT') >= arg.get("minimaal", 1)


def _modifiers(arg, omg):
    return sum(any(m.type == arg["soort"] for m in o.modifiers) for o in _meshes(omg)) >= arg.get("minimaal", 1)


def _lampen(arg, omg):
    lampen = [o for o in omg.objecten.values() if o.type == 'LIGHT']
    if arg.get("warm"):
        lampen = [o for o in lampen if o.data.color[0] > o.data.color[2] + 0.15]
    return len(lampen) >= arg.get("minimaal", 1)


def _camera_kijkt(arg, omg):
    camera = omg.scene.camera
    if camera is None:
        return False
    return any(predicaten.in_camerabeeld({"object": o.name}, omg) for o in _meshes(omg))


def _animatie(arg, omg):
    goed = 0
    for obj in omg.objecten.values():
        data = obj.animation_data.action if obj.animation_data else None
        if data is None:
            continue
        frames = {round(k.co.x) for bocht in predicaten._bochten(obj) for k in bocht.keyframe_points}
        goed += len(frames) >= arg.get("minimaal_keyframes", 2)
    return goed >= arg.get("objecten", 1)


def _seams_ergens(arg, omg):
    n = 0
    for obj in _meshes(omg):
        if obj.mode == 'EDIT':
            obj.update_from_editmode()
        n += sum(e.use_seam for e in obj.data.edges)
    return n >= arg.get("minimaal", 1)


def _ingekleurd_uv(arg, omg):
    return any(o.data.uv_layers for o in _meshes(omg))


def _botten_ergens(arg, omg):
    return any(o.type == 'ARMATURE' and len(o.data.bones) >= arg.get("minimaal", 2) for o in omg.objecten.values())


def _curves_ergens(arg, omg):
    return sum(o.type == 'CURVE' for o in omg.objecten.values()) >= arg.get("minimaal", 1)


def _kijkt_anders(arg, omg):
    return predicaten.kijkrichting_veranderd({"minimaal": arg.get("minimaal", 20)}, omg)


def _verplaatst_object(arg, omg):
    for naam, obj in omg.objecten.items():
        begin = omg.start_plek.get(naam)
        if begin is not None and obj.type != 'CAMERA' and (obj.location - begin).length >= arg["minimaal"]:
            return True
    return False


def _schuin_object(arg, omg):
    """Gedraaid rond minstens twee assen, of schuin ten opzichte van de vloer."""
    return any(sum(abs(h) > 0.03 for h in o.rotation_euler) >= 2 for o in _meshes(omg))


def _uitgerekt_object(arg, omg):
    return any(max(abs(s) for s in o.scale) / max(min(abs(s) for s in o.scale), 1e-6) >= arg.get("minimaal", 1.5) for o in _meshes(omg))


def _vervormd(arg, omg):
    """Een punt van een mesh staat ver van waar het bij het begin stond, of de mesh is nieuw en geen blok meer."""
    for obj in _meshes(omg):
        gegevens = predicaten.mesh_gegevens(obj)
        begin = omg.start_vertices.get(obj.name)
        if gegevens is None or begin is None or len(begin) != len(gegevens["co"]):
            if gegevens is not None and begin is not None:
                return True  # er zijn punten bij of af
            continue
        if any((a - b).length >= arg["minimaal"] for a, b in zip(gegevens["co"], begin)):
            return True
    return False


STANDAARDNAMEN = ("Cube", "Sphere", "Cylinder", "Cone", "Plane", "Torus", "Circle", "Icosphere", "Monkey")


def _eigen_namen(arg, omg):
    return sum(o.type == 'MESH' and not o.name.startswith(STANDAARDNAMEN) for o in omg.objecten.values()) >= arg["minimaal"]


def _punten_geselecteerd(arg, omg):
    for obj in _meshes(omg):
        if obj.mode != 'EDIT':
            continue
        obj.update_from_editmode()
        n = sum(v.select for v in obj.data.vertices)
        if arg.get("minimaal", 1) <= n <= arg.get("maximaal", 10 ** 9):
            return True
    return False


def _normalen_goed(arg, omg):
    """Elke rand loopt in twee vlakken de andere kant op, en de vorm heeft positief volume: alles wijst naar buiten."""
    for obj in _meshes(omg):
        if obj.mode == 'EDIT':
            obj.update_from_editmode()
        mesh = obj.data
        gezien = set()
        volume = 0.0
        for p in mesh.polygons:
            ids = list(p.vertices)
            for a, b in zip(ids, ids[1:] + ids[:1]):
                if (a, b) in gezien:
                    return False
                gezien.add((a, b))
            eerste = mesh.vertices[ids[0]].co
            for b, c in zip(ids[1:], ids[2:]):
                volume += eerste.dot(mesh.vertices[b].co.cross(mesh.vertices[c].co))
        if volume < 0 and all((b, a) in gezien for a, b in gezien):
            return False
    return True


def _camera_lens_anders(arg, omg):
    camera = omg.scene.camera
    return camera is not None and abs(camera.data.lens - 50.0) > 1.0


def _uv_anders(arg, omg):
    for obj in _meshes(omg):
        begin = omg.start_uv.get(obj.name)
        nu = predicaten.uv_coordinaten(obj)
        if nu and begin != nu:
            return True
    return False


def _animatie_van(arg, omg):
    """De waarde verandert echt: I zet bij Blender standaard plek, draaiing en grootte tegelijk vast."""
    for obj in omg.objecten.values():
        for b in predicaten._bochten(obj):
            waarden = [k.co.y for k in b.keyframe_points]
            if b.data_path == arg["pad"] and len(waarden) >= 2 and max(waarden) - min(waarden) >= 0.02:
                return True
    return False


def _interpolaties(arg, omg):
    soorten = {k.interpolation for obj in omg.objecten.values() for b in predicaten._bochten(obj) for k in b.keyframe_points[:-1]}
    return len(soorten) >= arg["minimaal"]


def _pose_veranderd(arg, omg):
    for obj in omg.objecten.values():
        if obj.type == 'ARMATURE' and obj.pose is not None:
            if any(b.rotation_quaternion.angle > 0.05 or max(abs(h) for h in b.rotation_euler) > 0.05 for b in obj.pose.bones):
                return True
    return False


def _curve_dik(arg, omg):
    return any(o.type == 'CURVE' and o.data.bevel_depth > 0 for o in omg.objecten.values())


def _geo_node(arg, omg):
    n = 0
    for obj in _meshes(omg):
        for mod in obj.modifiers:
            if mod.type == 'NODES' and mod.node_group is not None:
                n += sum(k.bl_idname == arg["soort"] and any(u.is_linked for u in k.outputs) for k in mod.node_group.nodes)
    return n >= arg.get("minimaal", 1)


def _rigid_bodies(arg, omg):
    return sum(o.rigid_body is not None and o.rigid_body.type == arg["soort"] for o in _meshes(omg)) >= arg.get("minimaal", 1)


def _deeltjes(arg, omg):
    return any(len(o.particle_systems) for o in _meshes(omg))


def _minder_vlakken(arg, omg):
    """Minder vlakken dan bij het begin, met een modifier of na Apply: wat je ziet telt, net als in de statistieken."""
    graaf = bpy.context.evaluated_depsgraph_get()
    for obj in _meshes(omg):
        begin = omg.start_mesh_aantal.get(obj.name, {}).get("FACE")
        if begin and len(obj.evaluated_get(graaf).data.polygons) <= begin * arg.get("factor", 0.9):
            return True
    return False


def _compositor_node(arg, omg):
    boom = omg.scene.compositing_node_group
    return boom is not None and any(k.bl_idname == arg["soort"] and any(u.is_linked for u in k.outputs) for k in boom.nodes)


EIGEN = {naam: globals()[f"_{naam}"] for naam in creatief_data.SCENEPREDICATEN}


def waar(pred, omg):
    """Eén controle uit creatief.yaml. Een fout telt als waar: liever geen tip dan een onterechte."""
    naam, arg = next(iter(pred.items()))
    try:
        if naam == "alle":
            return all(waar(deel, omg) for deel in arg)
        if naam == "een_van":
            return any(waar(deel, omg) for deel in arg)
        if naam == "niet":
            return not waar(arg, omg)
        if naam in EIGEN:
            return bool(EIGEN[naam](arg or {}, omg))
        return bool(predicaten.evalueer(pred, omg))
    except Exception as fout:
        print(f"{NAAM}: controle {naam} mislukt: {fout}")
        return True


# --- een beeld van het werk ------------------------------------------------------------------

def _kader(rv3d, objecten):
    """Zet het beeld passend om het werk: de richting blijft die van de student, een klein model vult zo het beeld."""
    hoeken = []
    for obj in objecten:
        d = obj.dimensions
        if obj.type == 'MESH' and not obj.hide_get() and not (max(d.x, d.y) > 6 and d.z < 0.05 * max(d.x, d.y)):  # geen vloer
            hoeken += [obj.matrix_world @ Vector(h) for h in obj.bound_box]
    if not hoeken or rv3d.view_perspective == 'CAMERA':
        return
    laag = Vector(min(h[i] for h in hoeken) for i in range(3))
    hoog = Vector(max(h[i] for h in hoeken) for i in range(3))
    rv3d.view_location = (laag + hoog) / 2
    rv3d.view_distance = max((hoog - laag).length * KADER, 1.0)


def vang_beeld(window, pad, breedte, hoogte, weergave=None):
    """Een beeld van het werk, in de kijkrichting van de student, zonder raster en gizmo's.

    Viewport-render: snel en zonder camera. De instellingen van de student gaan daarna terug.
    """
    area, region, space = onthulling.viewport(window)
    rv3d = space.region_3d
    oud_kijk = (rv3d.view_location.copy(), rv3d.view_distance)
    render = window.scene.render
    oud = (render.resolution_x, render.resolution_y, render.resolution_percentage, render.filepath,
           render.image_settings.media_type, render.image_settings.file_format, render.use_file_extension)
    oud_ruimte = (space.overlay.show_overlays, space.shading.type, space.show_gizmo)
    try:
        render.resolution_x, render.resolution_y, render.resolution_percentage = breedte, hoogte, 100
        render.image_settings.media_type = 'IMAGE'
        render.image_settings.file_format = 'PNG'
        render.use_file_extension = True
        render.filepath = str(pad)
        space.overlay.show_overlays = False
        space.show_gizmo = False
        if weergave:
            space.shading.type = weergave
        _kader(rv3d, window.scene.objects)
        with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
            bpy.ops.render.opengl(write_still=True, view_context=True)
    finally:
        render.resolution_x, render.resolution_y, render.resolution_percentage, render.filepath = oud[:4]
        render.image_settings.media_type, render.image_settings.file_format, render.use_file_extension = oud[4:]
        space.overlay.show_overlays, space.shading.type, space.show_gizmo = oud_ruimte
        rv3d.view_location, rv3d.view_distance = oud_kijk
    gemaakt = sorted(pad.parent.glob(pad.name + "*.png"), key=lambda p: p.stat().st_mtime)
    if not gemaakt:
        raise RuntimeError("geen beeld gemaakt")
    return gemaakt[-1]


# --- de fase ---------------------------------------------------------------------------------

class Fase:
    def __init__(self, motor):
        self.m = motor
        self.ronde = None
        self.tip_sleutel = None         # tekst van de laatste tip
        self.soort = None               # tip (scene), blik (het model zag dit), af of zelf
        self.melding = None
        self.van_model = False          # het model keek mee, dus de kaart meldt dat het mis kan zitten

    def kan(self, les):
        return bool(les and les.get("_creatief")) and not MAG_OVERSLAAN

    def _cfg(self):
        return self.m.les.get("_creatief") or {}

    def start(self):
        m, cfg = self.m, self.m.les["_creatief"]
        window = bpy.context.window_manager.windows[0]
        m.naar_object_mode(window)
        keuze = cfg.get("scene", "leeg")
        with bpy.context.temp_override(window=window, screen=window.screen):
            if keuze == "leeg":
                scenemodule.maak_leeg(instellingen_terug=False)
            elif keuze == "begin":
                scenemodule.bouw_beginscene(m.les, instellingen_terug=False)
        scenemodule.na_opbouw(window, f"{NAAM}: creatieve opdracht")
        self.wis()
        m.modus = "creatief"
        m.melding, m.hint_zinnen = None, []
        m.pas_ui_toe()
        _, _, space = onthulling.viewport(window)
        if space is not None:
            vangnet.zet_beginbeeld(space, m.les)
        m.omg = predicaten.Omgeving()
        m.stap_begin = time.monotonic()
        m._meet(window, begin=True)
        m._toon(lesloader.zinnen(m.les, "creatief"))

    def stop_ronde(self):
        """Niet meer wachten op het model; de laatste tip blijft staan."""
        if self.ronde is not None:
            self.ronde.stop()
            self.ronde = None

    def wis(self):
        if self.ronde is not None:
            self.ronde.stop()
        self.ronde, self.tip_sleutel, self.soort, self.melding, self.van_model = None, None, None, None, False

    def _toon_tip(self, sleutel, soort):
        self.tip_sleutel, self.soort, self.melding = sleutel, soort, None
        self.van_model = soort == "blik"
        zinnen = lesloader.zinnen(self.m.les, sleutel)
        if zinnen:
            audio.stop()
            audio.speel(self.m.les, zinnen[0])

    def tip_zinnen(self):
        return lesloader.zinnen(self.m.les, self.tip_sleutel) if self.tip_sleutel else []

    def geef_tip(self):
        m = self.m
        window = bpy.context.window_manager.windows[0]
        if self.ronde is not None and not self.ronde.klaar:
            return
        if m._loopt_operator(window):
            self.melding = T("Maak eerst af waar je mee bezig bent; druk dan nog een keer.")
            return
        if not m._meet(window):
            return
        controles = self._cfg().get("controles") or []
        for c in controles:
            if "scene" in c and not waar(c["scene"], m.omg):
                self._toon_tip(f"creatief_{c['id']}", "tip")
                return
        vragen = [(c["id"], c["beeld"]) for c in controles if "beeld" in c]
        if not vragen:
            self._toon_tip("creatief_af", "af")
            return
        kan, reden = ai_feedback.beschikbaar()
        if not kan:
            if reden == "geheugen":
                self.melding = T("Er is nu te weinig geheugen vrij om naar je werk te kijken. Kijk daarom zelf:")
            self._toon_tip("creatief_zelf", "zelf")
            return
        try:
            s = ai_feedback.instellingen()
            map_ = platform.gebruikersmap() / "tmp"
            map_.mkdir(parents=True, exist_ok=True)
            pad = vang_beeld(window, map_ / f"blik-{os.getpid()}-", *s["beeld"], weergave=self._cfg().get("weergave", "MATERIAL"))
        except Exception as fout:
            print(f"{NAAM}: beeld maken mislukt: {fout}")
            self._toon_tip("creatief_zelf", "zelf")
            return
        self.tip_sleutel, self.soort, self.melding = None, None, None
        self.ronde = ai_feedback.Ronde(pad, vragen)
        leerpadbalk.ververs()

    def status(self):
        """Wat de kaart meldt terwijl het model bezig is; None als het niet bezig is."""
        r = self.ronde
        if r is None or r.klaar:
            return None
        if r.fase == "laden":
            return T("Ik maak me klaar om naar je werk te kijken. Je kunt gewoon doorwerken.")
        return T("Ik kijk naar je werk vanuit jouw kijkrichting ({} van {}). Je kunt gewoon doorwerken.").format(r.nummer, len(r.vragen))

    def tik(self):
        r = self.ronde
        if r is not None and r.klaar:
            self.ronde = None
            leerpadbalk.ververs()  # de knop Geef me een tip mag weer aan
            if r.fase == "fout":
                print(f"{NAAM}: AI-blik mislukt: {r.fout}")
                self.melding = T("Kijken naar je werk lukte nu niet. Kijk daarom zelf:")
                self.tip_sleutel, self.soort = "creatief_zelf", "zelf"
            elif r.nee:
                self._toon_tip(f"creatief_{r.nee}", "blik")
            else:
                self._toon_tip("creatief_af", "af")
                self.van_model = True

    def bewaar_werk(self):
        """Het werk van de student gaat niet verloren: een beeld en het bestand in Afbeeldingen/Blenama4D/Eigen werk."""
        m = self.m
        window = bpy.context.window_manager.windows[0]
        if not m.omg.start_objecten and not _meshes_in(window):
            return
        try:
            map_ = platform.afbeeldingenmap() / "Eigen werk"
            map_.mkdir(parents=True, exist_ok=True)
            naam = re.sub(r'[\\/:*?"<>|]', "", f"H{m.les['nummer']:02d} {m.les['titel']}")
            m.naar_object_mode(window)
            with bpy.context.temp_override(window=window, screen=window.screen):
                bpy.ops.wm.save_as_mainfile(filepath=str(map_ / f"{naam}.blend"), copy=True, check_existing=False)
            beeld = vang_beeld(window, map_ / f"{naam}-", 960, 720, weergave=self._cfg().get("weergave", "MATERIAL"))
            doel = map_ / f"{naam}.png"
            doel.unlink(missing_ok=True)
            beeld.replace(doel)
        except Exception as fout:
            print(f"{NAAM}: eigen werk bewaren mislukt: {fout}")

    def verder(self):
        self.bewaar_werk()
        self.wis()
        self.m.naar_volgend_hoofdstuk()

    def herhaal(self):
        self.m._toon(lesloader.zinnen(self.m.les, "creatief"))

    def weergave(self):
        return {"status": self.status(), "melding": self.melding, "tip": self.tip_zinnen(), "soort": self.soort, "model": self.van_model}


def _meshes_in(window):
    return [o for o in window.scene.objects if o.type == 'MESH']
