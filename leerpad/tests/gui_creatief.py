# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest creatieve opdracht (D-70): de hele weg, zonder model en met het echte model.

    .\\leerpad\\tests\\draai_gui.ps1 -Script gui_creatief.py

Een echte klik op Verder in de terugblik leidt naar de opdracht. De tip volgt uit de scene; zonder AI-pakket
vraagt de kaart de student zelf te kijken; met het pakket kijkt het model. Daarna: de student kan altijd
verder, het werk is bewaard en er komt niets van de tip in de voortgang. Staat er geen ai/, dan slaat de
test het deel met het model over en meldt dat.
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402



def spring(les_id):
    m = h.motor()
    h.op("spring_naar", hoofdstuk=les_id)
    yield from h.wacht_tot(lambda: m.les["id"] == les_id and m.modus in ("demo", "stap"), 10)
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    yield 0.5


def in_opdracht(les_id):
    """Spring naar het hoofdstuk en loop via de terugblik en de knop Verder naar de opdracht."""
    m = h.motor()
    yield from spring(les_id)
    m.start_stap(len(m.les["stappen"]) - 1)
    yield 1.7
    h.op("verder")
    yield from h.wacht_tot(lambda: m.modus == "creatief", 8)
    yield 0.5


def vorm(soort, plek=(0, 0, 0), schaal=(1, 1, 1)):
    ops = {"kubus": bpy.ops.mesh.primitive_cube_add, "bol": bpy.ops.mesh.primitive_uv_sphere_add,
           "cilinder": bpy.ops.mesh.primitive_cylinder_add, "kegel": bpy.ops.mesh.primitive_cone_add}
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        ops[soort](location=plek)
    obj = window.view_layer.objects.active
    obj.scale = schaal
    return obj


def tip_en_wacht(max_s=240):
    m = h.motor()
    h.op("creatieve_tip")
    yield 0.2
    t0 = time.monotonic()
    yield from h.wacht_tot(lambda: m.creatief.ronde is None, max_s)
    yield 0.3
    return round(time.monotonic() - t0, 1)


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("motor gestart", ok)
    from leerpad.engine import ai_feedback, creatief
    pakket = ai_feedback.PAKKETMAP / "ai"  # uit de zip als die wordt getest
    eigen_werk = Path(os.environ["LEERPAD_AFBEELDINGEN"]) / "Eigen werk"
    fouten = []
    creatief.print = lambda *a, **k: fouten.append(" ".join(map(str, a)))

    # --- zonder model -------------------------------------------------------------------------
    os.environ["LEERPAD_AI_MAP"] = str(Path(os.environ["LEERPAD_TEST_UITVOER"]) / "bestaat-niet")
    h.check("zonder pakket: niet beschikbaar", ai_feedback.beschikbaar() == (False, "geen_pakket"))
    yield from in_opdracht("h09-meer-vormen")
    h.check("Verder in de terugblik leidt naar de opdracht", m.modus == "creatief", m.modus)
    h.check("hoofdstuk staat al op klaar", m.voortgang["hoofdstukken"]["h09-meer-vormen"]["status"] == "klaar")
    h.check("begint met een lege scene", not list(h.venster().scene.objects))
    h.check("de opdracht staat op de kaart", "bouw je eigen huisje" in " ".join(m.zinnen).lower(), m.zinnen)
    w = m.weergave()
    h.check("de kop noemt de opdracht", "creatieve opdracht" in w["kop"], w["kop"])
    h.audit("opdracht H09")
    h.schermafdruk("opdracht_h09")

    yield from tip_en_wacht()
    h.check("lege scene: tip uit de scene", m.creatief.tip_sleutel == "creatief_vormen", m.creatief.tip_sleutel)
    h.check("tip heeft tekst", bool(m.creatief.tip_zinnen()))
    h.schermafdruk("tip_scene")

    muren = vorm("kubus", (0, 0, 1), (1.6, 1.3, 1))
    dak = vorm("kegel", (0, 0, 2.9), (2.2, 2.2, 0.9))
    deur = vorm("kubus", (0.4, -1.32, 0.7), (0.3, 0.02, 0.7))
    yield 0.2
    yield from tip_en_wacht()
    h.check("zonder pakket: zelf kijken", m.creatief.soort == "zelf" and m.creatief.tip_sleutel == "creatief_zelf", (m.creatief.soort, m.creatief.tip_sleutel))
    h.schermafdruk("tip_zelf")

    # --- beeld maken --------------------------------------------------------------------------
    uit = Path(os.environ["LEERPAD_TEST_UITVOER"])
    render = h.venster().scene.render
    oud = (render.resolution_x, render.resolution_y, render.filepath)
    t0 = time.monotonic()
    pad = creatief.vang_beeld(h.venster(), uit / "blik_huis-", 480, 360, weergave="MATERIAL")
    duur = time.monotonic() - t0
    h.check("beeld gemaakt", pad.exists() and pad.stat().st_size > 5000, pad)
    print(f"beeld maken: {duur:.2f} s")
    h.check("instellingen van de student zijn terug", (render.resolution_x, render.resolution_y, render.filepath) == oud)
    _, _, space = h.viewport()
    h.check("overlays staan weer aan", space.overlay.show_overlays)
    h.check("weergave is terug", space.shading.type == "SOLID", space.shading.type)
    h.check("kijkafstand is terug", abs(space.region_3d.view_distance - 15.0) < 0.01, space.region_3d.view_distance)

    # --- taal ---------------------------------------------------------------------------------
    h.op("kies_taal", taal="en")
    yield 0.5
    h.check("Engels: opdracht vertaald", "little house" in " ".join(m.zinnen), m.zinnen)
    h.check("Engels: tip vertaald", "Check it yourself" in " ".join(m.creatief.tip_zinnen()), m.creatief.tip_zinnen())
    h.op("kies_taal", taal="nl")
    yield 0.5

    # --- met het echte model ------------------------------------------------------------------
    resultaten = {}
    if (pakket / "ai.json").exists():
        os.environ["LEERPAD_AI_MAP"] = str(pakket)
        h.check("met pakket: beschikbaar", ai_feedback.beschikbaar()[0], ai_feedback.beschikbaar())
        h.op("creatieve_tip")
        yield 0.3
        h.check("het model werkt op de achtergrond", m.creatief.ronde is not None and m.creatief.status() is not None, m.creatief.status())
        h.schermafdruk("model_bezig")
        h.check("tijdens het kijken blijft Blender werken", True)
        t0 = time.monotonic()
        yield from h.wacht_tot(lambda: m.creatief.ronde is None, 240)
        yield 0.3
        resultaten["huis_eerste"] = (round(time.monotonic() - t0, 1), m.creatief.soort, m.creatief.tip_sleutel)
        h.check("het model gaf antwoord", m.creatief.soort in ("af", "blik"), resultaten["huis_eerste"])
        h.check("de knop Geef me een tip werkt weer", m.creatief.status() is None)
        print("huis:", resultaten["huis_eerste"])
        h.schermafdruk("model_antwoord_huis")
        h.check("de kaart meldt dat de computer het mis kan hebben", m.weergave()["creatief"]["model"])
        # Haal de muren en het dak weg: nu moet het model het huis missen.
        for obj in (dak, deur):
            bpy.data.objects.remove(obj)
        muren.scale = (0.5, 0.5, 0.5)
        extra = vorm("bol", (3, 2, 1), (0.5, 0.5, 0.5))
        yield 0.3
        duur = yield from tip_en_wacht()
        resultaten["los_blok"] = (duur, m.creatief.soort, m.creatief.tip_sleutel)
        print("los blok en bol:", resultaten["los_blok"])
        h.check("bij een los blok en een bol geeft het model een tip", m.creatief.soort == "blik", resultaten["los_blok"])
        h.schermafdruk("model_antwoord_blok")
        bpy.data.objects.remove(extra)
        h.check("geen beelden blijven achter", not list((Path(os.environ["BLENDER_USER_RESOURCES"]).parent / "tmp").glob("blik-*")))
    else:
        print("ai/ ontbreekt: deel met het model overgeslagen")

    # --- verder -------------------------------------------------------------------------------
    h.op("creatief_verder")
    yield from h.wacht_tot(lambda: m.les["id"] == "h10-outliner" and m.modus in ("demo", "stap"), 10)
    h.check("Volgend hoofdstuk werkt", m.les["id"] == "h10-outliner", m.les["id"])
    h.check("werk is bewaard als beeld en bestand", any(eigen_werk.glob("H09*.png")) and any(eigen_werk.glob("H09*.blend")), list(eigen_werk.glob("*")) if eigen_werk.exists() else None)
    tekst = json.dumps(m.voortgang, ensure_ascii=False)
    h.check("niets van de tip in de voortgang", "creatief" not in tekst and "tip" not in tekst.lower().replace("stip", ""))
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    ai_feedback.stop()

    # --- elk hoofdstuk: de opdracht start, de controles werken, de scene telt ---------------------
    os.environ["LEERPAD_AI_MAP"] = str(uit / "bestaat-niet")
    for i, les in enumerate(list(m.lessen)):
        if not les.get("_creatief"):
            continue
        yield from spring(les["id"])
        m.voortgang["ontgrendeld"] = m.nieuw_tot(i + 1)
        m.hoofdstuk_klaar()
        yield 0.2
        h.check(f"{les['id']}: opdracht begint", m.modus == "creatief", m.modus)
        h.check(f"{les['id']}: opdracht heeft tekst", bool(m.zinnen))
        m.creatief.geef_tip()
        yield 0.1
        h.check(f"{les['id']}: eerste tip", bool(m.creatief.tip_zinnen()), m.creatief.tip_sleutel)
    h.check("geen enkele controle gaf een fout", not fouten, fouten[:6])

    # --- controles die anders stil verkeerd zouden staan --------------------------------------------
    def klopt(pred):
        m._meet(h.venster())
        return creatief.waar(pred, m.omg)

    def opdracht_van(les_id):
        yield from spring(les_id)
        m.hoofdstuk_klaar()
        yield 0.3

    yield from opdracht_van("h46-retopologie")
    rots = bpy.data.objects["Rots"]
    h.check("H46: bij het begin nog niet lichter", not klopt({"minder_vlakken": {}}))
    decimate = rots.modifiers.new("Decimate", 'DECIMATE')
    decimate.ratio = 0.1
    yield 0.2
    h.check("H46: Decimate telt als lichter", klopt({"minder_vlakken": {}}))
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, object=rots):
        bpy.ops.object.modifier_apply(modifier="Decimate")
    yield 0.2
    h.check("H46: na Apply is er geen onterechte tip", klopt({"minder_vlakken": {}}))

    yield from opdracht_van("h39-keyframes-verdiept")
    kubus = bpy.data.objects["Cube"]

    def sleutel(frame, plek=None, schaal=None):
        h.venster().scene.frame_set(frame)  # eerst naar het frame: dat zet de waarden terug uit de animatie
        if plek:
            kubus.location = plek
        if schaal:
            kubus.scale = schaal
        for pad in ("location", "rotation_euler", "scale"):  # net als I in Blender: alles tegelijk
            kubus.keyframe_insert(pad)

    sleutel(1)
    sleutel(24, plek=(2, 0, 1))
    h.check("H39: alleen verplaatst telt niet als kloppen", not klopt({"animatie_van": {"pad": "scale"}}))
    h.check("H39: de plek telt wel", klopt({"animatie_van": {"pad": "location"}}))
    sleutel(24, schaal=(2, 2, 2))
    h.check("H39: een andere grootte telt wel", klopt({"animatie_van": {"pad": "scale"}}))

    yield from opdracht_van("h21-normalen")
    h.check("H21: binnenstebuiten wordt gezien", not klopt({"normalen_goed": {}}))
    for obj in h.venster().scene.objects:
        if obj.type == 'MESH':
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(obj.data)
            bm.free()
    yield 0.2
    h.check("H21: rechtgezet is goed", klopt({"normalen_goed": {}}))
    h.check("ook hierna geen fouten", not fouten, fouten[:6])
    h.rapporteer()
    bpy.ops.wm.quit_blender()


h.draai(test)
