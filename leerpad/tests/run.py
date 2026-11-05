# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless tests van de lesmotor: validator, voortgang, predicaten, UI-register, whitelist.

    app\\blender\\blender.exe -b --factory-startup --python-exit-code 1 --python leerpad\\tests\\run.py
"""

import copy
import json
import math
import os
import sys
import tempfile
import traceback
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from mathutils import Euler, Quaternion, Vector  # noqa: E402

from leerpad.engine import lesloader, predicaten, schema, sneltoetsen, ui_register, validatie, voortgang  # noqa: E402

TESTS = []


def test(functie):
    TESTS.append(functie)
    return functie


# --- validator -----------------------------------------------------------------------------

def _echte():
    register, lessen, fouten = lesloader.laad_alles()
    return register, lessen, fouten


@test
def echte_lessen_zijn_geldig():
    _, lessen, fouten = _echte()
    assert lessen, "geen lessen gevonden"
    assert not fouten, fouten


def _kapot(wijzig):
    register, lessen, _ = _echte()
    lessen = [dict(les, stappen=copy.deepcopy(les["stappen"]), _teksten=copy.deepcopy(les["_teksten"])) for les in lessen]
    wijzig(register, lessen)
    return validatie.valideer(register, lessen)


@test
def twee_nieuwe_elementen_in_een_stap_is_fout():
    def wijzig(r, lessen):
        lessen[0]["stappen"][1]["nieuw"] = ["toets.orbit", "toets.zoom"]
    assert any("hoogstens één nieuw" in f for f in _kapot(wijzig))


@test
def verder_bij_nieuw_element_is_fout():
    def wijzig(r, lessen):
        lessen[0]["stappen"][1]["klaar_als"] = {"knop": "verder"}
    assert any("D-22" in f for f in _kapot(wijzig))


@test
def nieuw_element_zonder_hoe_is_fout():
    def wijzig(r, lessen):
        sleutel = lessen[0]["stappen"][1]["tekst"]
        lessen[0]["_teksten"][sleutel] = {"waarom": ["Alleen waarom."]}
    assert any("mist 'hoe'" in f for f in _kapot(wijzig))


@test
def hoe_voor_waarom_is_fout():
    def wijzig(r, lessen):
        sleutel = lessen[0]["stappen"][1]["tekst"]
        lessen[0]["_teksten"][sleutel] = {"hoe": ["Eerst hoe."], "waarom": ["Dan waarom."]}
    assert any("eerst waarom" in f for f in _kapot(wijzig))


@test
def onbekend_predicaat_en_ui_id_zijn_fout():
    def wijzig(r, lessen):
        lessen[0]["stappen"][1]["klaar_als"] = {"kan_vliegen": {}}
        lessen[0]["stappen"][2]["nieuw"] = "toets.bestaat_niet"
    fouten = _kapot(wijzig)
    assert any("onbekend predicaat" in f for f in fouten), fouten
    assert any("onbekend UI-ID" in f for f in fouten), fouten


@test
def hoofdstuk_zonder_terugblik_of_eindopdracht_is_fout():
    def wijzig(r, lessen):
        lessen[0]["stappen"] = [s for s in lessen[0]["stappen"] if s.get("soort") not in ("terugblik", "eindopdracht")]
    fouten = _kapot(wijzig)
    assert any("terugblik" in f for f in fouten) and any("eindopdracht" in f for f in fouten), fouten


@test
def ontbrekende_tekst_en_veld_zijn_fout():
    def wijzig(r, lessen):
        lessen[0]["stappen"][0]["tekst"] = "bestaat_niet"
        del lessen[0]["stappen"][1]["klaar_als"]
    fouten = _kapot(wijzig)
    assert any("ontbreekt in teksten" in f for f in fouten) and any("'klaar_als' ontbreekt" in f for f in fouten), fouten


@test
def register_met_onbekend_mechanisme_is_fout():
    def wijzig(r, lessen):
        r["toets.raar"] = {"mechanisme": "toverstaf"}
    assert any("onbekend mechanisme" in f for f in _kapot(wijzig))


@test
def schema_en_predicaten_zijn_gelijk():
    assert set(schema.PREDICATEN) == set(predicaten.PREDICATEN), set(schema.PREDICATEN) ^ set(predicaten.PREDICATEN)


# --- voortgang -----------------------------------------------------------------------------

def _gebruikersmap():
    map_ = Path(tempfile.mkdtemp(prefix="axionomy-test-"))
    (map_ / "blender").mkdir()
    os.environ["BLENDER_USER_RESOURCES"] = str(map_ / "blender")
    return map_


@test
def voortgang_opslaan_en_laden():
    map_ = _gebruikersmap()
    data = voortgang.nieuw()
    data["naam"] = "Één Test"
    voortgang.markeer_stap(data, "h01-ruimte", "welkom")
    voortgang.ontgrendel(data, ["toets.orbit", "toets.orbit"])
    voortgang.bewaar(data)
    geladen, melding = voortgang.laad()
    assert melding is None and geladen["naam"] == "Één Test", (melding, geladen)
    assert geladen["ontgrendeld"] == ["toets.orbit"]
    assert geladen["hoofdstukken"]["h01-ruimte"]["voltooide_stappen"] == ["welkom"]
    assert not (map_ / "voortgang.json.tmp").exists()


@test
def kapotte_voortgang_valt_terug_op_backup():
    map_ = _gebruikersmap()
    data = voortgang.nieuw()
    data["naam"] = "Eerste"
    voortgang.bewaar(data)
    data["naam"] = "Tweede"
    voortgang.bewaar(data)  # Eerste is nu de back-up
    (map_ / "voortgang.json").write_text("{kapot", encoding="utf-8")
    geladen, melding = voortgang.laad()
    assert geladen["naam"] == "Eerste" and melding, (geladen["naam"], melding)


@test
def alles_kapot_geeft_nieuwe_voortgang_en_bewaart_het_oude():
    map_ = _gebruikersmap()
    (map_ / "voortgang.json").write_text("{kapot", encoding="utf-8")
    (map_ / "voortgang.json.bak").write_text("[]", encoding="utf-8")
    geladen, melding = voortgang.laad()
    assert geladen["naam"] == "" and melding
    assert list(map_.glob("voortgang-kapot-*.json"))


@test
def oud_bestand_zonder_nieuwe_sleutels_wordt_aangevuld():
    map_ = _gebruikersmap()
    (map_ / "voortgang.json").write_text(json.dumps({"schema": 1, "naam": "Oud"}), encoding="utf-8")
    geladen, melding = voortgang.laad()
    assert geladen["naam"] == "Oud" and geladen["ontgrendeld"] == [] and melding is None


# --- predicaten ----------------------------------------------------------------------------

def _omg(rotatie, afstand=15.0, kijkpunt=(0, 0, 0), start=None, **velden):
    kijk = predicaten.Kijk(rotatie, afstand, Vector(kijkpunt))
    return predicaten.Omgeving(kijk=kijk, start_kijk=start or kijk, **velden)


BOVEN = Quaternion((1, 0, 0, 0))
VOOR = Euler((math.radians(90), 0, 0)).to_quaternion()
ZIJ = Euler((math.radians(90), 0, math.radians(90))).to_quaternion()
SCHUIN = Quaternion((0.7124, 0.4411, 0.2874, 0.4641)).normalized()


@test
def kijkrichtingen():
    ev = predicaten.evalueer
    assert ev({"kijkt_van_boven": {}}, _omg(BOVEN))
    assert not ev({"kijkt_van_boven": {}}, _omg(SCHUIN))
    assert ev({"as_horizontaal": {"as": "X"}}, _omg(VOOR))
    assert not ev({"as_horizontaal": {"as": "Y"}}, _omg(VOOR))
    assert ev({"as_horizontaal": {"as": "Y"}}, _omg(ZIJ))
    assert not ev({"as_horizontaal": {"as": "X"}}, _omg(SCHUIN))
    assert ev({"kijkt_langs_as": {"as": "Y"}}, _omg(VOOR))
    onder = Euler((math.radians(150), 0, 0)).to_quaternion()
    assert ev({"kijkt_van_onder": {}}, _omg(onder)) and not ev({"kijkt_van_onder": {}}, _omg(SCHUIN))


@test
def veranderingen_tegenover_stapbegin():
    ev = predicaten.evalueer
    start = predicaten.Kijk(SCHUIN, 15.0, Vector((0, 0, 0)))
    assert ev({"kijkrichting_veranderd": {"minimaal": 30}}, _omg(VOOR, start=start))
    assert not ev({"kijkrichting_veranderd": {"minimaal": 30}}, _omg(SCHUIN, start=start))
    assert ev({"afstand_veranderd": {"minimaal": 0.4}}, _omg(SCHUIN, afstand=8.0, start=start))
    assert not ev({"afstand_veranderd": {"minimaal": 0.4}}, _omg(SCHUIN, afstand=12.0, start=start))
    assert ev({"kijkpunt_verschoven": {"minimaal": 0.1, "relatief": True}}, _omg(SCHUIN, kijkpunt=(2, 0, 0), start=start))
    assert not ev({"kijkpunt_verschoven": {"minimaal": 0.1, "relatief": True}}, _omg(SCHUIN, kijkpunt=(1, 0, 0), start=start))


@test
def stippen_dichtbij_en_midden_in_beeld():
    ev = predicaten.evalueer
    stip = [4, 3, 2]
    dichtbij = _omg(SCHUIN, afstand=4.0, kijkpunt=stip)
    assert ev({"punt_dichtbij": {"punt": stip, "afstand": 6}}, dichtbij)
    assert not ev({"punt_dichtbij": {"punt": stip, "afstand": 6}}, _omg(SCHUIN, afstand=15.0, kijkpunt=stip))
    assert not ev({"punt_dichtbij": {"punt": stip, "afstand": 6}}, _omg(SCHUIN, afstand=4.0, kijkpunt=(4, 6, 2)))
    pred = {"punten_bekeken": {"punten": [stip, [-5, 2, 3]], "afstand": 6}}
    assert not ev(pred, dichtbij)
    dichtbij.kijk = predicaten.Kijk(SCHUIN, 4.0, Vector((-5, 2, 3)))
    assert ev(pred, dichtbij)  # de eerste stip is onthouden


class _Obj:
    def __init__(self, plek, geselecteerd=False):
        self.location = Vector(plek)
        self._sel = geselecteerd

    def select_get(self):
        return self._sel


@test
def objecten_en_combinaties():
    ev = predicaten.evalueer
    kubus = _Obj((2.0, 0.0, 0.0), True)
    omg = _omg(SCHUIN, objecten={"Cube": kubus}, start_plek={"Cube": Vector((0, 0, 0))})
    assert ev({"geselecteerd": {"object": "Cube"}}, omg)
    assert ev({"alle": [{"verplaatst": {"object": "Cube", "as": "X", "minimaal": 1}},
                        {"niet_verplaatst": {"object": "Cube", "assen": ["Y", "Z"]}}]}, omg)
    assert ev({"verplaatst_langs_een_as": {"object": "Cube", "minimaal": 1}}, omg)
    assert not ev({"verplaatst_over_assen": {"object": "Cube", "aantal": 2}}, omg)
    assert ev({"niet": {"bestaat": {"object": "Sphere"}}}, omg)
    assert ev({"een_van": [{"bestaat": {"object": "Sphere"}}, {"bestaat": {"object": "Cube"}}]}, omg)
    assert ev({"positie_bij": {"object": "Cube", "punt": [2, 0, 0.1], "afstand": 0.2}}, omg)
    omg.gebeurtenissen.update({"knop:verder", "undo"})
    assert ev({"knop": "verder"}, omg) and ev({"ongedaan_gemaakt": True}, omg)


@test
def annuleren_wordt_herkend():
    kubus = _Obj((0, 0, 0))
    omg = _omg(SCHUIN, objecten={"Cube": kubus})
    pred = {"modaal_geannuleerd": {"operator": "transform.translate", "object": "Cube"}}
    omg.modaal = {"TRANSFORM_OT_translate"}
    assert not predicaten.evalueer(pred, omg)
    kubus.location = Vector((1, 0, 0))     # tijdens G beweegt hij mee
    assert not predicaten.evalueer(pred, omg)
    kubus.location = Vector((0, 0, 0))     # rechtsklik: terug
    omg.modaal = set()
    assert predicaten.evalueer(pred, omg)
    # Neerzetten (niet annuleren) telt niet.
    omg2 = _omg(SCHUIN, objecten={"Cube": _Obj((0, 0, 0))})
    omg2.modaal = {"TRANSFORM_OT_translate"}
    predicaten.evalueer(pred, omg2)
    omg2.objecten["Cube"].location = Vector((1, 0, 0))
    omg2.modaal = set()
    assert not predicaten.evalueer(pred, omg2)


class _Draaibaar(_Obj):
    """Nep-object met rotatie en schaal, zoals predicaten ze lezen."""

    def __init__(self, plek=(0, 0, 0), rotatie=(0, 0, 0), schaal=(1, 1, 1)):
        super().__init__(plek)
        self.rotation_euler = Euler(rotatie)
        self.scale = Vector(schaal)

    @property
    def matrix_world(self):
        from mathutils import Matrix
        return (Matrix.Translation(self.location) @ self.rotation_euler.to_matrix().to_4x4()
                @ Matrix.Diagonal((*self.scale, 1.0)))


@test
def draaien_schalen_en_wijzen():
    ev = predicaten.evalueer
    pijl = _Draaibaar()
    omg = _omg(SCHUIN, objecten={"Arrow": pijl}, start_rotatie={"Arrow": Quaternion()},
               start_schaal={"Arrow": Vector((1, 1, 1))})
    pijl.rotation_euler = Euler((0, 0, math.radians(90)))
    assert ev({"gedraaid": {"object": "Arrow", "as": "Z", "minimaal": 89, "maximaal": 91}}, omg)
    assert not ev({"gedraaid": {"object": "Arrow", "as": "X", "minimaal": 30}}, omg)
    assert ev({"wijst_naar": {"object": "Arrow", "punt": [-5, 0, 0]}}, omg)      # +Y na 90° rond Z → -X
    pijl.rotation_euler = (Euler((0, math.radians(45), 0)).to_matrix() @ Euler((0, 0, math.radians(90))).to_matrix()).to_euler()
    assert ev({"wijst_naar": {"object": "Arrow", "punt": [-4, 0, 4]}}, omg)
    pijl.scale = Vector((2, 2, 2))
    assert ev({"geschaald": {"object": "Arrow", "factor": 2}}, omg)
    assert not ev({"geschaald": {"object": "Arrow", "as": "Z", "verschil": 0.3}}, omg)
    pijl.scale = Vector((1, 1, 1.5))
    assert ev({"geschaald": {"object": "Arrow", "as": "Z", "verschil": 0.3}}, omg)
    assert not ev({"geschaald": {"object": "Arrow", "verschil": 0.25}}, omg)     # niet uniform
    pijl.scale = Vector((2, 0.5, 0.1))
    assert ev({"schaal_bij": {"object": "Arrow", "schaal": [2, 0.5, 0.1]}}, omg)
    omg.kijk.perspectief = 'ORTHO'
    assert ev({"perspectief": {"is": "ORTHO"}}, omg)


# --- UI-register en whitelist --------------------------------------------------------------

@test
def tijdelijk_uit_haalt_gizmo_weg():
    register, _, _ = _echte()
    ids = {"toets.orbit", "gizmo.verplaats", "overlay.as_x", "leerpadknop.beginbeeld"}
    vol = ui_register.bereken(register, ids)
    zonder = ui_register.bereken(register, ids, ["gizmo.verplaats"])
    assert "show_gizmo_object_translate" in vol.gizmos and not zonder.gizmos
    assert vol.overlay == {"show_axis_x": True} and vol.knoppen == {"beginbeeld"}
    assert len(zonder.toetsen) == len(vol.toetsen) - 1


@test
def materialen_en_nodes():
    import bpy
    from leerpad.engine import scene
    ev = predicaten.evalueer
    bol = scene.maak_bol("Testbol")
    kubus = scene.maak_kubus("Testkubus")
    assert bol.data.uv_layers, "een mesh van de motor heeft een UV-map (nodig voor een Image Texture)"
    omg = _omg(SCHUIN, objecten={"Testbol": bol, "Testkubus": kubus})
    assert not ev({"materiaal": {"object": "Testbol"}}, omg)
    mat = scene.maak_materiaal(bol, kleur=(0.1, 0.3, 0.8))
    assert ev({"materiaal": {"object": "Testbol"}}, omg)
    assert mat.node_tree.nodes.active is None and not any(n.select for n in mat.node_tree.nodes)
    omg.start_nodes = {"Testbol": predicaten.node_toestand(bol)}
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    uit = mat.node_tree.nodes["Material Output"]
    kleur = {"shader_invoer": {"object": "Testbol", "invoer": "Base Color", "veranderd": True}}
    assert not ev(kleur, omg)
    bsdf.inputs["Base Color"].default_value = (0.9, 0.3, 0.8, 1.0)
    assert ev(kleur, omg)
    assert ev({"shader_invoer": {"object": "Testbol", "invoer": "Roughness", "minimaal": 0.4, "maximaal": 0.6}}, omg)
    # Kiezen en verslepen
    assert not ev({"node_geselecteerd": {"object": "Testbol", "node": "ShaderNodeBsdfPrincipled"}}, omg)
    bsdf.select = True
    mat.node_tree.nodes.active = bsdf
    assert ev({"node_geselecteerd": {"object": "Testbol", "node": "ShaderNodeBsdfPrincipled"}}, omg)
    verplaatst = {"node_verplaatst": {"object": "Testbol", "node": "ShaderNodeBsdfPrincipled", "minimaal": 60}}
    assert not ev(verplaatst, omg)
    bsdf.location.x -= 100
    assert ev(verplaatst, omg)
    # Verbinden en losmaken
    verbonden = {"node_verbonden": {"object": "Testbol", "van": "ShaderNodeBsdfPrincipled",
                                    "naar": "ShaderNodeOutputMaterial", "invoer": "Surface"}}
    assert ev(verbonden, omg)
    mat.node_tree.links.remove(uit.inputs["Surface"].links[0])
    assert ev({"niet": verbonden}, omg)
    # Image Texture: bestaat, met afbeelding, gekoppeld aan Base Color (dan telt de waarde niet meer)
    beeld = mat.node_tree.nodes.new("ShaderNodeTexImage")
    assert ev({"node_bestaat": {"object": "Testbol", "node": "ShaderNodeTexImage"}}, omg)
    assert not ev({"node_bestaat": {"object": "Testbol", "node": "ShaderNodeTexImage", "afbeelding": True}}, omg)
    beeld.image = bpy.data.images.new("testbeeld", 4, 4)
    assert ev({"node_bestaat": {"object": "Testbol", "node": "ShaderNodeTexImage", "afbeelding": True}}, omg)
    mat.node_tree.links.new(beeld.outputs["Color"], bsdf.inputs["Base Color"])
    assert ev({"shader_invoer": {"object": "Testbol", "invoer": "Base Color", "gekoppeld": "ShaderNodeTexImage"}}, omg)
    assert not ev(kleur, omg)
    # Color Ramp: standaard zwart-wit telt niet als gekleurd
    verloop = mat.node_tree.nodes.new("ShaderNodeValToRGB")
    assert not ev({"kleurverloop_gekleurd": {"object": "Testbol"}}, omg)
    verloop.color_ramp.elements[0].color = (0.8, 0.1, 0.0, 1.0)
    assert ev({"kleurverloop_gekleurd": {"object": "Testbol"}}, omg)
    # Verschillende kleuren: de kubus heeft nog geen materiaal, daarna grijs, daarna rood
    paar = {"kleuren_verschillend": {"objecten": ["Testbol", "Testkubus"]}}
    beeld_link = bsdf.inputs["Base Color"].links[0]
    mat.node_tree.links.remove(beeld_link)
    assert not ev(paar, omg)
    scene.maak_materiaal(kubus)
    assert not ev(paar, omg)
    kubus.active_material.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.9, 0.1, 0.1, 1)
    assert ev(paar, omg)
    # Beeld in de Shader Editor: zoom of schuif relatief aan de breedte
    omg.start_node_beeld = (0, 0, 100, 50)
    omg.node_beeld = (0, 0, 110, 55)
    assert not ev({"node_beeld_veranderd": {"minimaal": 0.25}}, omg)
    omg.node_beeld = (-20, 0, 140, 80)
    assert ev({"node_beeld_veranderd": {"minimaal": 0.25}}, omg)
    for obj in (bol, kubus):
        bpy.data.objects.remove(obj)
    scene.maak_leeg()
    assert "testbeeld" not in bpy.data.images and not [m for m in bpy.data.materials if m.users == 0]


def _kmi(idname, type_, value="PRESS", shift=0, ctrl=0, alt=0, any_=False):
    return SimpleNamespace(idname=idname, type=type_, value=value, shift=shift, ctrl=ctrl, alt=alt, any=any_)


@test
def whitelist_let_op_modifiers():
    klik = {"keymap": "3D View", "operator": "view3d.select", "toets": "LEFTMOUSE", "waarde": "CLICK"}
    assert sneltoetsen.toegestaan("3D View", _kmi("view3d.select", "LEFTMOUSE", "CLICK"), [klik])
    assert not sneltoetsen.toegestaan("3D View", _kmi("view3d.select", "LEFTMOUSE", "CLICK", shift=1), [klik])
    assert not sneltoetsen.toegestaan("Object Mode", _kmi("view3d.select", "LEFTMOUSE", "CLICK"), [klik])
    g = {"keymap": "Object Mode", "operator": "transform.translate", "toets": "G"}
    assert not sneltoetsen.toegestaan("Object Mode", _kmi("transform.translate", "LEFTMOUSE", "CLICK_DRAG"), [g])
    gizmo = {"keymap": ["Generic Gizmo"], "operator": "gizmogroup.gizmo_tweak", "toets": "LEFTMOUSE", "elke_modifier": True}
    assert sneltoetsen.toegestaan("Generic Gizmo", _kmi("gizmogroup.gizmo_tweak", "LEFTMOUSE", any_=True, shift=-1), [gizmo])


@test
def opname_wordt_netjes_gemaakt():
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "inspreken"))
    import verwerk
    sr, rng = 48000, np.random.default_rng(1)
    t = np.arange(sr * 5) / sr
    x = rng.normal(0, 0.0005, len(t))                      # zachte kamerruis
    x[:300] += 0.5                                         # de toetsaanslag bij het starten
    spraak = (t > 1.0) & (t < 3.0)
    x[spraak] += 0.05 * np.sin(2 * np.pi * 200 * t[spraak])  # 2 s "spraak", vrij zacht
    u = verwerk.verwerk(x, sr, "Een zin van ongeveer vijf woorden")
    assert u["audio"] is not None and not u["waarschuwingen"], u["waarschuwingen"]
    assert 2.2 < u["duur"] < 2.5, u["duur"]                # 2 s plus de marges; stilte en klik zijn weg
    rms = float(np.sqrt(np.mean(u["audio"] ** 2)))
    assert abs(20 * np.log10(rms) - verwerk.DOEL_DB) < 1.5, rms   # even hard als de rest
    assert float(np.max(np.abs(u["audio"]))) <= 10 ** (verwerk.PIEK_DB / 20) + 1e-3
    # Stilte: geen stem. Te hard: melding. Een lange zin in 2 s: melding.
    assert verwerk.verwerk(rng.normal(0, 0.0005, sr * 3), sr)["waarschuwingen"] == ["geen_stem"]
    hard = np.clip(x * 40, -1, 1)
    assert "te_hard" in verwerk.verwerk(hard, sr)["waarschuwingen"]
    lang = " ".join(["woord"] * 40)
    assert "te_kort" in verwerk.verwerk(x, sr, lang)["waarschuwingen"]
    assert verwerk.verwerk(np.zeros(100), sr)["waarschuwingen"] == ["geen_stem"]


@test
def motor_speelt_een_opname_af():
    import aud
    import wave
    import numpy as np
    from leerpad.engine import audio
    with tempfile.TemporaryDirectory() as map_:
        map_ = Path(map_)
        (map_ / "audio").mkdir()
        wav = map_ / "t.wav"
        t = np.arange(96000) / 48000
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(48000)
            w.writeframes((np.sin(2 * np.pi * 220 * t) * 9000).astype(np.int16).tobytes())
        aud.Sound(str(wav)).write(str(map_ / "audio" / "a.ogg"), 48000, aud.CHANNELS_MONO, aud.FORMAT_S16,
                                  aud.CONTAINER_OGG, aud.CODEC_OPUS, 64000, 4096)
        les = {"_map": map_, "_audio": {"Een zin.": "a.ogg", "Weg.": "bestaat-niet.ogg"}}
        assert audio.bestand(les, "Een zin.") is not None
        assert abs(audio.duur(les, "Een zin.") - 2.4) < 0.15, audio.duur(les, "Een zin.")  # 2 s plus 0,4 s rust
        assert audio.bestand(les, "Weg.") is None and audio.duur(les, "Weg.") == audio.leesduur("Weg.")


@test
def sculpten_curves_en_booleans():
    import bpy
    from leerpad.engine import scene
    klei = scene.maak_klei("Clay", (0, 0, 0))
    omg = predicaten.Omgeving(objecten={"Clay": klei}, scene=bpy.context.scene)
    omg.start_vertices["Clay"] = predicaten.mesh_gegevens(klei)["co"]
    assert len(klei.data.polygons) == 5120 and all(p.use_smooth for p in klei.data.polygons)
    assert predicaten.evalueer({"vlakken": {"object": "Clay", "minimaal": 5000, "maximaal": 6000}}, omg)
    klei.data.vertices[0].co *= 1.2
    klei.data.vertices[1].co *= 0.8
    omg._mesh = {}
    assert predicaten.evalueer({"klei_richting": {"object": "Clay", "richting": "uit", "minimaal": 0.2}}, omg)
    assert predicaten.evalueer({"klei_richting": {"object": "Clay", "richting": "in", "minimaal": 0.2}}, omg)
    assert not predicaten.evalueer({"klei_richting": {"object": "Clay", "richting": "uit", "minimaal": 0.6}}, omg)
    mod = klei.modifiers.new("D", 'DECIMATE')
    mod.ratio = 0.1
    assert predicaten.evalueer({"vlakken": {"object": "Clay", "maximaal": 600}}, omg)

    data = bpy.data.curves.new("Lijn", 'CURVE')
    spline = data.splines.new('BEZIER')
    spline.bezier_points.add(1)
    lijn = bpy.data.objects.new("Lijn", data)
    bpy.context.scene.collection.objects.link(lijn)
    omg.objecten["Lijn"] = lijn
    omg.start_curve["Lijn"] = predicaten.curve_coordinaten(lijn)
    assert predicaten.evalueer({"curve_punten": {"object": "Lijn", "minimaal": 2}}, omg)
    assert not predicaten.evalueer({"curve_punten": {"object": "Lijn", "minimaal": 3}}, omg)
    assert not predicaten.evalueer({"curve_vervormd": {"object": "Lijn", "minimaal": 0.3}}, omg)
    spline.bezier_points[0].co.z = 1.0
    assert predicaten.evalueer({"curve_vervormd": {"object": "Lijn", "minimaal": 0.3}}, omg)
    assert not predicaten.evalueer({"curve_dikte": {"object": "Lijn", "minimaal": 0.02}}, omg)
    data.bevel_depth = 0.1
    assert predicaten.evalueer({"curve_dikte": {"object": "Lijn", "minimaal": 0.02}}, omg)

    blok = scene.maak_kubus("Block")
    mes = scene.maak_cilinder("Cutter")
    tweede = scene.maak_cilinder("Drill")
    omg.objecten.update(Block=blok, Cutter=mes, Drill=tweede)
    assert not predicaten.evalueer({"boolean_met": {"object": "Block", "mes": "Cutter"}}, omg)
    blok.modifiers.new("A", 'BOOLEAN').object = mes
    blok.modifiers.new("B", 'BOOLEAN').object = tweede
    assert predicaten.evalueer({"boolean_met": {"object": "Block", "mes": "Cutter"}}, omg)
    assert predicaten.evalueer({"boolean_met": {"object": "Block", "mes": "Drill"}}, omg)


@test
def elk_hoofdstuk_is_vertaald():
    register, lessen, fouten = lesloader.laad_alles()
    assert not validatie.valideer_vertaling(lessen, "en"), validatie.valideer_vertaling(lessen, "en")[:8]
    _, engels, fouten = lesloader.laad_alles(taal="en")
    assert not fouten, fouten[:8]
    assert all(a["id"] == b["id"] and a["nummer"] == b["nummer"] for a, b in zip(lessen, engels))
    # De titel en de teksten zijn echt Engels, en namen volgen in de scene en de controles.
    h01 = next(les for les in engels if les["nummer"] == 1)
    assert h01["titel"] == "The Space" and "Welcome" in " ".join(lesloader.zinnen(h01, "welkom"))


@test
def namen_worden_vertaald_in_scene_en_controles():
    d = Path(tempfile.mkdtemp())
    (d / "h99-test").mkdir()
    (d / "h99-test" / "les.yaml").write_text(
        "id: h99-test\nnummer: 99\ntitel: Test\nleerdoel: x\n"
        "beginscene:\n  - {soort: kubus, naam: Doos}\n"
        "stappen:\n  - {id: a, tekst: a, klaar_als: {bestaat: {object: Doos}}, herhaling: [{titel: Nog eens, hoofdstuk: h99-test}]}\n",
        encoding="utf-8")
    (d / "h99-test" / "teksten.nl.yaml").write_text("a:\n  waarom: [Eerst.]\n  hoe: [Dan.]\n", encoding="utf-8")
    (d / "h99-test" / "teksten.en.yaml").write_text(
        "_les: {titel: Test EN, leerdoel: y}\n_links: {Nog eens: Again}\n_namen: {Doos: Box}\n"
        "a:\n  waarom: [First.]\n  hoe: [Then.]\n", encoding="utf-8")
    les = lesloader.laad_lessen(d, "en")[0]
    assert les["beginscene"][0]["naam"] == "Box" and les["stappen"][0]["klaar_als"] == {"bestaat": {"object": "Box"}}
    assert les["titel"] == "Test EN" and les["stappen"][0]["herhaling"][0]["titel"] == "Again"
    assert lesloader.zinnen(les, "a") == ["First.", "Then."]
    nl = lesloader.laad_lessen(d, "nl")[0]
    assert nl["beginscene"][0]["naam"] == "Doos" and not validatie.valideer_vertaling([nl], "en")
    (d / "h99-test" / "teksten.en.yaml").write_text("_les: {titel: T, leerdoel: y}\n", encoding="utf-8")
    assert validatie.valideer_vertaling([nl], "en")


@test
def interface_vertaalt_en_valt_terug():
    from leerpad.engine import taal
    taal.zet("en")
    assert taal.T("Verder") == "Next" and taal.T("Onbekende tekst") == "Onbekende tekst"
    taal.zet("nl")
    assert taal.T("Verder") == "Verder"
    taal.zet("xx")
    assert taal.huidig() == "nl"


@test
def elk_hoofdstuk_hoort_bij_een_leerfase():
    fasen = lesloader.laad_leerfasen()
    for les in _echte()[1]:
        assert any(f["van"] <= les["nummer"] <= f["tot"] for f in fasen), les["id"]


@test
def timers_blijven_aan():
    # Afspelen (TIMER0) en vloeiende beeldovergangen (TIMER1) zijn geen invoer van de student.
    assert sneltoetsen.systeem(_kmi("screen.animation_step", "TIMER0", "ANY", any_=True))
    assert sneltoetsen.systeem(_kmi("view2d.smoothview", "TIMER1", "ANY", any_=True))
    assert not sneltoetsen.systeem(_kmi("view3d.select", "LEFTMOUSE", "CLICK"))
    # Deze timer is niet nodig en stond altijd dicht; met hem aan zagen we een crash (D-58).
    assert not sneltoetsen.systeem(_kmi("screen.region_blend", "TIMERREGION", "ANY", any_=True))


@test
def ai_feedback_beslist_voorzichtig():
    from leerpad.engine import ai_feedback
    k = ai_feedback.kansen({"A": -3.0, "B": -0.2, "C": -4.0}, 1.0)
    assert abs(sum(k) - 1) < 1e-9 and k[1] > k[0] > k[2]
    assert ai_feedback.is_nee(k)
    assert not ai_feedback.is_nee(ai_feedback.kansen({"A": -0.8, "B": -0.7, "C": -3.0}, 1.0))  # twijfel: geen tip
    p = ai_feedback.prompt("Is it a house?", "<m>")
    assert p.startswith("<|im_start|>user\n<m>") and "Question: Is it a house?\nA: yes\nB: no\nC: unknown" in p
    assert p.endswith("<think>\n\n</think>\n\n")


@test
def ai_pakket_is_optioneel():
    from leerpad.engine import ai_feedback
    oud = os.environ.get("LEERPAD_AI_MAP")
    os.environ["LEERPAD_AI_MAP"] = tempfile.mkdtemp()
    try:
        assert ai_feedback.beschikbaar() == (False, "geen_pakket")
    finally:
        if oud is None:
            del os.environ["LEERPAD_AI_MAP"]
        else:
            os.environ["LEERPAD_AI_MAP"] = oud


@test
def creatieve_opdracht_wordt_gecontroleerd():
    from leerpad.engine import creatief_data
    goed = {"id": "x", "_teksten": {"creatief": ["a"], "creatief_af": ["b"], "creatief_zelf": ["c"], "creatief_een": ["d"], "creatief_twee": ["e"]},
            "_creatief": {"scene": "leeg", "controles": [{"id": "een", "scene": {"objecten": {"minimaal": 2}}}, {"id": "twee", "beeld": "Is it a house?"}]}}
    fouten = []
    creatief_data.valideer_les(goed, fouten)
    assert not fouten, fouten
    for fout, deel in [({"id": "een", "scene": {"bestaat": {"object": "Cube"}}}, "eigen namen"),
                       ({"id": "een", "scene": {"verzonnen": {}}}, "onbekende controle"),
                       ({"id": "drie", "beeld": "Is it a house?"}, "ontbreekt"),
                       ({"id": "een", "beeld": "geen vraag"}, "vraagteken"),
                       ({"id": "een", "scene": {"objecten": {}}, "beeld": "Is it?"}, "precies")]:
        fouten = []
        creatief_data.valideer_les({**goed, "_creatief": {"controles": [fout]}}, fouten)
        assert any(deel in f for f in fouten), (fout, fouten)


@test
def creatieve_opdracht_blijft_formatief():
    """De tips zijn teksten van een mens zonder cijfer, en de voortgang kent geen veld voor feedback."""
    assert "tip" not in json.dumps(voortgang.nieuw()) and "creatief" not in json.dumps(voortgang.nieuw())
    _, lessen, _ = lesloader.laad_alles()
    for les in lessen:
        for c in (les.get("_creatief") or {}).get("controles", []):
            for zin in lesloader.zinnen(les, f"creatief_{c['id']}"):
                assert not any(w in zin.lower().split() for w in ("cijfer", "voldoende", "onvoldoende")), zin


@test
def verdieping_staat_los_van_de_leerlijn():
    """Een verdieping telt niet mee, en de controle kent de regels (D-74)."""
    data = voortgang.nieuw()
    voortgang.markeer_klaar(data, "h17-extruderen/gang")
    assert data["verdiepingen"]["h17-extruderen/gang"]["status"] == "klaar" and not data["hoofdstukken"]
    register, lessen, fouten = lesloader.laad_alles()
    assert not fouten, fouten[:3]
    pilot = {les["id"]: [v["id"].split("/")[1] for v in les["_verdiepingen"]] for les in lessen if les["_verdiepingen"]}
    assert pilot["h17-extruderen"][0] == "onzichtbare-vlakken" and pilot["h17-extruderen"][-1] == "gang", pilot
    assert all(v.get("_hoofdstuk") == les["id"] and v["nummer"] == les["nummer"] for les in lessen for v in les["_verdiepingen"])
    v = next(x for les in lessen for x in les["_verdiepingen"])
    for wijziging, deel in [({"soort": "iets"}, "soort is een van"), ({"minuten": "kort"}, "heel getal"), ({"demo": "demo.py"}, "geen demo"),
                            ({"stappen": [{**v["stappen"][0], "soort": "eindopdracht"}]}, "alleen gewone stappen")]:
        f = []
        validatie._valideer_les({**v, **wijziging}, register, {les["id"] for les in lessen}, f)
        assert any(deel in regel for regel in f), (wijziging, f[:3])



@test
def testfeedback_alleen_in_testversie_en_een_zip():
    """D-78: zonder marker geen Feedback; een opmerking wordt json, versturen maakt één zip en laat de voortgang met rust."""
    import zipfile
    from leerpad.engine import testfeedback
    oud = {k: os.environ.get(k) for k in ("LEERPAD_TESTVERSIE", "LEERPAD_AFBEELDINGEN")}
    afbeeldingen = Path(tempfile.mkdtemp(prefix="axionomy-feedback-"))
    os.environ["LEERPAD_AFBEELDINGEN"] = str(afbeeldingen)
    os.environ.pop("LEERPAD_TESTVERSIE", None)
    try:
        assert not testfeedback.actief(), "zonder testversie.txt hoort er geen Feedback-knop te zijn"
        os.environ["LEERPAD_TESTVERSIE"] = "1"
        assert testfeedback.actief()
        _, lessen, _ = lesloader.laad_alles()
        les = next(x for x in lessen if x["id"] == "h11-exacte-getallen")
        stap_i = next(i for i, s in enumerate(les["stappen"]) if s["id"] == "eindopdracht")
        voortgang_voor = {"naam": "Één Tester", "hoofdstukken": {}}
        m = SimpleNamespace(les=les, stap=les["stappen"][stap_i], stap_i=stap_i, modus="stap", verdieping=None,
                            voortgang=copy.deepcopy(voortgang_voor), stap_begin=0.0, hint_getoond=False,
                            omg=predicaten.Omgeving())
        png = afbeeldingen / "scherm.png"
        png.write_bytes(b"\x89PNG nep")
        pad = testfeedback.bewaar(m, "fout", "  Schaal telt niet mee  ", png)
        data = json.loads(pad.read_text(encoding="utf-8"))
        assert data["opmerking"] == "Schaal telt niet mee" and data["soort"] == "fout", data
        assert data["hoofdstuk"]["id"] == "h11-exacte-getallen" and data["stap"]["nummer"] == stap_i + 1
        assert data["stap"]["totaal"] == len(les["stappen"]) and data["stap"]["klaar_als"] == les["stappen"][stap_i]["klaar_als"]
        assert data["schermafdruk"] == pad.with_suffix(".png").name and pad.with_suffix(".png").exists() and not png.exists()
        assert isinstance(data["objecten"], list) and data["versie"]
        testfeedback.bewaar(m, "idee", "", None)
        assert testfeedback.aantal() == 2
        zippad = testfeedback.verstuur("Één Tester")
        assert zippad.parent == afbeeldingen / "Feedback" and "feedback-Een-Tester-" in zippad.name, zippad.name
        with zipfile.ZipFile(zippad) as zf:
            namen = zf.namelist()
            assert sum(n.endswith(".json") for n in namen) == 2 and sum(n.endswith(".png") for n in namen) == 1, namen
            assert "Schaal telt niet mee" in zf.read("overzicht.txt").decode("utf-8")
        assert testfeedback.aantal() == 0 and testfeedback.verstuur("x") is None
        assert len(list((afbeeldingen / "Feedback" / "verstuurd").rglob("*.json"))) == 2
        assert m.voortgang == voortgang_voor, "feedback mag de voortgang niet veranderen"
    finally:
        for k, w in oud.items():
            if w is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = w
        testfeedback._aantal = None


def main():
    mislukt = 0
    for functie in TESTS:
        try:
            functie()
            print(f"OK   {functie.__name__}")
        except Exception:
            mislukt += 1
            print(f"FOUT {functie.__name__}")
            traceback.print_exc()
    print(f"\n{len(TESTS) - mislukt} geslaagd, {mislukt} mislukt")
    if mislukt:
        sys.exit(1)


main()
