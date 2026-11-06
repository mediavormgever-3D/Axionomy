# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest Feedback in een testversie (D-78).

Start bij H03 (voortgang_na_h02.json). Zonder testversie geen knop; met LEERPAD_TESTVERSIE=1
wel. Een opmerking via de echte dialoog (muis en toetsen) en een via de operator, daarna
versturen: één zip, de stap en de voortgang blijven zoals ze waren.
"""

import json
import os
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

# Plek in de dialoog ten opzichte van de muis bij het openen, gemeten op de schermafdruk
# bij UI-schaal 1 (1920x1080); bij een andere schaal schuift alles mee.
TEKSTVELD = (-233, -85)
BEWAAR = (-86, -142)


def bij_muis(muis, verschil):
    s = bpy.context.preferences.system.ui_scale
    return int(muis[0] + verschil[0] * s), int(muis[1] + verschil[1] * s)


def tf():
    from leerpad.engine import testfeedback
    return testfeedback


def voortgang_zonder_tijd(m):
    """De voortgang zonder de tijd per hoofdstuk: die loopt gewoon door tijdens de test."""
    data = json.loads(json.dumps(m.voortgang))
    for hoofdstuk in data.get("hoofdstukken", {}).values():
        hoofdstuk.pop("seconden", None)
    return json.dumps(data, sort_keys=True)


def op_invoke(naam):
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        getattr(bpy.ops.leerpad, naam)('INVOKE_DEFAULT')


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    if m.modus == "demo":
        h.toets('ESC')
    ok = yield from h.wacht_tot(lambda: m.modus == "stap" and m.les["id"] == "h03-standpunten", 15)
    h.check("Start in H03", ok, (m.modus, m.les and m.les["id"]))
    yield 1.0

    os.environ.pop("LEERPAD_TESTVERSIE", None)
    h.check("Gewone versie: geen Feedback", not tf().actief())
    h.check("Gewone versie: de operator weigert", not bpy.ops.leerpad.feedback.poll())
    h.schermafdruk("balk_gewoon")

    os.environ["LEERPAD_TESTVERSIE"] = "1"
    from leerpad.ui.leerpadbalk import ververs
    ververs()
    yield 0.8
    h.check("Testversie: Feedback staat aan", tf().actief() and bpy.ops.leerpad.feedback.poll())
    h.schermafdruk("balk_testversie")

    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.call_menu(name="LEERPAD_MT_feedback")
    yield 0.8
    h.schermafdruk("menu_feedback")
    h.toets('ESC')
    yield 0.5

    stap_voor, voortgang_voor = m.stap["id"], voortgang_zonder_tijd(m)

    # 1. Via de echte dialoog: openen, typen, bewaren
    mx, my = h.midden()
    h.muis(mx, my)
    yield 0.3
    op_invoke("feedback")
    yield 1.0
    h.check("Dialoog: schermafdruk van het moment van klikken", tf().bezig_pad().exists())
    h.schermafdruk("dialoog_open")
    vx, vy = bij_muis((mx, my), TEKSTVELD)
    h.muis(vx, vy)
    yield 0.4
    h.klik(vx, vy)
    yield 0.4
    yield from h.typ_tekst("De pijl staat links")
    h.druk('RET')
    yield 0.4
    h.schermafdruk("dialoog_ingevuld")
    bx, by = bij_muis((mx, my), BEWAAR)
    h.muis(bx, by)
    yield 0.4
    h.klik(bx, by)
    ok = yield from h.wacht_tot(lambda: tf().aantal() == 1, 5)
    h.check("Dialoog: opmerking bewaard", ok, tf().aantal())
    lijst = tf().wachtend()
    data = json.loads(lijst[0].read_text(encoding="utf-8")) if lijst else {}
    h.check("Dialoog: de getypte tekst staat erin", data.get("opmerking") == "De pijl staat links", data.get("opmerking"))
    h.check("Dialoog: hoofdstuk en stap kloppen", data.get("hoofdstuk", {}).get("id") == "h03-standpunten"
            and data.get("stap", {}).get("id") == stap_voor and data.get("stap", {}).get("totaal") == len(m.les["stappen"]),
            (data.get("hoofdstuk"), data.get("stap", {}).get("id")))
    png = lijst[0].with_suffix(".png") if lijst else None
    h.check("Dialoog: schermafdruk erbij", bool(png and png.exists() and png.stat().st_size > 10000), png)
    h.check("Dialoog: de objecten van de scene staan erin", any(o["naam"] == "Cube" for o in data.get("objecten", [])))
    h.check("Dialoog: geen achtergebleven schermafdruk", not tf().bezig_pad().exists())
    yield 0.5
    h.schermafdruk("na_bewaren")

    # 2. Annuleren laat niets achter
    h.muis(mx, my)
    op_invoke("feedback")
    yield 0.8
    h.toets('ESC', plek=(mx, my))
    yield 0.6
    h.check("Annuleren: niets bewaard en geen schermafdruk over", tf().aantal() == 1 and not tf().bezig_pad().exists(),
            (tf().aantal(), tf().bezig_pad().exists()))

    # 3. Via de operator (zoals een script): schermafdruk op dat moment
    h.op("feedback", soort="idee", tekst="Snappen met Ctrl uitleggen")
    yield 0.6
    h.check("Operator: tweede opmerking", tf().aantal() == 2, tf().aantal())

    h.check("De stap is niet veranderd", m.modus in ("stap", "goed") and m.stap["id"] == stap_voor, (m.modus, m.stap["id"]))
    h.check("De voortgang is niet veranderd", voortgang_zonder_tijd(m) == voortgang_voor)

    # 4. Versturen: één zip
    h.op("feedback_versturen")
    yield 0.8
    zips = sorted((tf().map_()).glob("*.zip"))
    h.check("Versturen: één zip in Afbeeldingen/Axionomy/Feedback", len(zips) == 1, [z.name for z in zips])
    if zips:
        with zipfile.ZipFile(zips[0]) as zf:
            namen = zf.namelist()
            overzicht = zf.read("overzicht.txt").decode("utf-8") if "overzicht.txt" in namen else ""
        h.check("Versturen: twee opmerkingen en hun schermafdrukken", sum(n.endswith(".json") for n in namen) == 2
                and sum(n.endswith(".png") for n in namen) == 2, namen)
        h.check("Versturen: het overzicht noemt H03 en de stap", "H03 stap" in overzicht and "De pijl staat links" in overzicht, overzicht[-300:])
    h.check("Versturen: daarna niets meer te versturen", tf().aantal() == 0 and not bpy.ops.leerpad.feedback_versturen.poll())
    h.check("Versturen: melding voor de tester", bool(m.melding) and ".zip" in m.melding, m.melding)
    yield 0.6
    h.schermafdruk("na_versturen")


h.draai(test)
