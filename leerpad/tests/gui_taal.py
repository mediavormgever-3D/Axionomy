# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest taalkeuze (D-63): het menu, de teksten, de voortgang en de vertaalde objectnamen.

Drie startpunten, gekozen op het voortgangsbestand:
    voortgang_nieuw.json        wisselen van taal, tijdens demo, stap en Edit Mode
    voortgang_na_h35_en.json    opnieuw starten: de taal is onthouden, de scene is meteen vertaald
    voortgang_zonder_naam.json  de eerste start: taalknoppen in de naamvraag
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402


RIJ_TAAL, RIJ_NAAM, RIJ_OK = 0.148, 0.0875, 0.022  # hoogte in het venster, zie eerste_start


def taal():
    from leerpad.engine import taal as t
    return t


def zinnen(m, sleutel):
    from leerpad.engine import lesloader
    return lesloader.zinnen(m.les, sleutel)


def op_schijf():
    from leerpad.engine import voortgang
    return json.loads(voortgang.pad().read_text(encoding="utf-8"))


def spring(les_id):
    m = h.motor()
    h.op("spring_naar", hoofdstuk=les_id)
    ok = yield from h.wacht_tot(lambda: m.les["id"] == les_id and m.modus in ("demo", "stap"), 10)
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    yield 1.0
    return ok


def menu(naam):
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.call_menu(name=naam)
    yield 0.8


def wissel(code):
    """Via de operator van het menu; het echte menu zelf is apart getest."""
    h.op("kies_taal", taal=code)
    yield 0.6


def namen_in_scene():
    return {o.name for o in bpy.data.objects}


def hoofdrun(m):
    t = taal()
    h.check("Begint in het Nederlands", t.huidig() == "nl", t.huidig())
    h.check("Nederlandse titel", m.les["titel"] != "The Space", m.les["titel"])
    h.check("Nederlands: Verder blijft Verder", t.T("Verder") == "Verder")

    # Tijdens de demo wisselen: de demo loopt door, de ondertitel wordt Engels
    h.check("H01 begint met de demo", m.modus == "demo", m.modus)
    yield from menu("LEERPAD_MT_taal")
    h.schermafdruk("menu_taal")
    h.druk('E')  # eerste letter van English, in het geopende menu
    ok = yield from h.wacht_tot(lambda: t.huidig() == "en", 5)
    h.check("Menu: English gekozen", ok, t.huidig())
    h.check("Tijdens de demo: de demo loopt door", m.modus == "demo", m.modus)
    h.check("Tijdens de demo: Engelse ondertitel", m.zinnen == zinnen(m, "demo"), m.zinnen[:1])
    h.check("Titel is Engels", m.les["titel"] == "The Space", m.les["titel"])
    h.check("Interface is Engels", t.T("Verder") == "Next" and t.T("Reset stap") == "Reset Step")
    h.check("Voortgang onthoudt de taal", m.voortgang.get("taal") == "en")
    h.check("Taal staat ook op schijf", op_schijf().get("taal") == "en", op_schijf().get("taal"))
    yield 0.5
    h.schermafdruk("demo_engels")
    h.toets('ESC')
    ok = yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    h.check("Demo overslaan werkt in het Engels", ok)
    yield 1.0
    h.check("Stap in het Engels", m.zinnen == zinnen(m, m.stap["tekst"]), m.zinnen[:1])
    h.check("Stap: nog geen Engelse opname, dus geen Nederlandse stem", not m.les.get("_audio"), m.les.get("_audio"))
    h.schermafdruk("stap_engels")
    h.audit("Engels H01")

    # Een hoofdstuk zonder vertaalde namen: wisselen laat de stap en de scene staan
    ok = yield from spring("h04-draaien")
    h.check("Naar H04", ok)
    stap = m.stap["id"]
    yield from h.klik_object("Arrow" if h.object_("Arrow") else m.les["beginscene"][0]["naam"])
    ok = yield from h.wacht_tot(lambda: m.stap and m.stap["id"] != stap, 5)
    h.check("H04 reageert in het Engels", ok, m.stap["id"] if m.stap else None)
    stap_i, voor = m.stap_i, namen_in_scene()
    selectie = [o.name for o in bpy.context.selected_objects]
    yield from wissel("nl")
    h.check("H04 naar NL: zelfde stap", m.stap_i == stap_i, m.stap_i)
    h.check("H04 naar NL: zelfde scene", namen_in_scene() == voor)
    h.check("H04 naar NL: selectie blijft", [o.name for o in bpy.context.selected_objects] == selectie)
    h.check("H04 naar NL: tekst is Nederlands", m.zinnen == zinnen(m, m.stap["tekst"]) and t.T("Verder") == "Verder")
    h.audit("H04 NL")
    yield from wissel("en")
    h.check("H04 naar EN: zelfde stap", m.stap_i == stap_i, m.stap_i)

    # Hoofdstuk met vertaalde namen: de scene, de controles en het spel kloppen samen
    ok = yield from spring("h36-seams")
    h.check("Naar H36", ok)
    alles = namen_in_scene()
    h.check("H36 EN: objecten heten Can en Box", {"Can", "Box"} <= alles and not {"Blik", "Doos"} & alles, sorted(alles))
    controles = json.dumps(m.les["stappen"])
    h.check("H36 EN: de controles zoeken Can", "Can" in controles and "Blik" not in controles)
    yield from h.klik_object("Can")
    h.toets('TAB')
    yield 0.6
    h.toets('TWO')
    ok = yield from h.wacht_op_stap("lus", "h36-seams", 5)
    h.check("H36 EN: de eerste stap reageert op Can", ok, h.stap_id())
    h.schermafdruk("h36_engels")

    # Wisselen in Edit Mode, met een andere objectnaam: het hoofdstuk begint netjes opnieuw
    h.check("H36: staat in Edit Mode", bpy.context.mode == 'EDIT_MESH', bpy.context.mode)
    yield from wissel("nl")
    yield 1.0
    alles = namen_in_scene()
    h.check("H36 NL: opnieuw bij stap 1", m.stap_i == 0 and m.modus == "stap", (m.stap_i, m.modus))
    h.check("H36 NL: Object Mode", bpy.context.mode == 'OBJECT', bpy.context.mode)
    h.check("H36 NL: objecten heten Blik en Doos", {"Blik", "Doos"} <= alles and not {"Can", "Box"} & alles, sorted(alles))
    yield from h.klik_object("Blik")
    h.toets('TAB')
    yield 0.6
    h.toets('TWO')
    ok = yield from h.wacht_op_stap("lus", "h36-seams", 5)
    h.check("H36 NL: de eerste stap reageert op Blik", ok, h.stap_id())
    h.audit("H36 NL")
    yield from wissel("en")
    yield 1.0
    h.check("H36 terug naar EN: Can en Box", {"Can", "Box"} <= namen_in_scene(), sorted(namen_in_scene()))

    # Andere vertaalde namen en het getypte H10
    ok = yield from spring("h10-outliner")
    h.check("Naar H10", ok)
    controles = json.dumps(m.les["stappen"])
    h.check("H10 EN: student typt Box", "Box" in controles and "Doos" not in controles)
    ok = yield from spring("h24-shading")
    h.check("Naar H24", ok)
    h.check("H24 EN: de Core zit in de bol", "Core" in namen_in_scene() and "Kern" not in namen_in_scene())

    # Textures onder de Engelse naam, en de controle die erbij hoort
    ok = yield from spring("h37-textuur-controleren")
    h.check("Naar H37", ok)
    h.check("H37 EN: de kist heet Chest", "Chest" in namen_in_scene() and "Kist" not in namen_in_scene())
    controles = json.dumps(m.les["stappen"])
    h.check("H37 EN: de controle zoekt wood", '"naam_begint": "wood"' in controles)
    afbeeldingen = Path(os.environ["LEERPAD_AFBEELDINGEN"])
    gevonden = {p.name for p in afbeeldingen.rglob("*.png")}
    h.check("Textures: wood.png en tiles.png staan klaar", {"wood.png", "tiles.png"} <= gevonden, sorted(gevonden))

    # Het menu Hoofdstukken en de voortgangskaart in het Engels (beoordeeld op de schermafdruk)
    yield from menu("LEERPAD_MT_hoofdstukken")
    h.schermafdruk("menu_hoofdstukken_engels")
    h.druk('ESC')
    yield 0.5
    voor = {p.name for p in afbeeldingen.rglob("*.png")}
    h.op("voortgangskaart")
    ok = yield from h.wacht_tot(lambda: {p.name for p in afbeeldingen.rglob("*.png")} - voor, 10)
    h.check("Voortgangskaart in het Engels gemaakt", ok)
    for pad in afbeeldingen.rglob("*.png"):
        if pad.name not in voor:
            pad.replace(h.UITVOER / "kaart_engels.png")
    yield 0.5
    h.schermafdruk("balk_engels")
    h.audit("Engels H37")


def herstart(m):
    t = taal()
    h.check("Herstart: de taal is onthouden", t.huidig() == "en", t.huidig())
    h.check("Herstart: Engelse titel", m.les["id"] == "h36-seams" and m.les["titel"] == "Seams", m.les["titel"])
    alles = namen_in_scene()
    h.check("Herstart: de scene is meteen vertaald", {"Can", "Box"} <= alles and not {"Blik", "Doos"} & alles, sorted(alles))
    if m.modus == "demo":
        h.check("Herstart: de demo is Engels", m.zinnen == zinnen(m, "demo"), m.zinnen[:1])
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
        yield 1.0
    h.check("Herstart: de stap is Engels", m.zinnen == zinnen(m, m.stap["tekst"]), m.zinnen[:1])
    yield from h.klik_object("Can")
    h.toets('TAB')
    yield 0.6
    h.toets('TWO')
    ok = yield from h.wacht_op_stap("lus", "h36-seams", 5)
    h.check("Herstart: de eerste stap reageert op Can", ok, h.stap_id())
    h.schermafdruk("herstart_engels")


def eerste_start(m):
    t = taal()
    window = h.venster()
    yield 1.5
    h.schermafdruk("naamvraag_nl")
    h.check("Eerste start: geen naam, begint in het Nederlands", not m.voortgang.get("naam") and t.huidig() == "nl")
    # De dialoog staat bij de muis, hier linksonder; plekken gemeten op de schermafdruk.
    w, v = window.width, window.height
    h.klik(int(w * 0.17), int(v * RIJ_TAAL))
    ok = yield from h.wacht_tot(lambda: t.huidig() == "en", 3)
    h.check("Eerste start: knop English in de naamvraag", ok, t.huidig())
    yield 0.8
    h.schermafdruk("naamvraag_en")
    h.check("Eerste start: lessen zijn nu Engels", m.les["titel"] == "The Space", m.les["titel"])
    h.check("Eerste start: voortgang onthoudt de taal", m.voortgang.get("taal") == "en")
    h.check("Eerste start: de demo loopt in het Engels", m.zinnen == zinnen(m, "demo"), m.zinnen[:1])
    # De dialoog staat nog open: naam invullen en bevestigen
    h.muis(int(w * 0.115), int(v * RIJ_NAAM))  # eerst erboven: een knop reageert pas als hij actief is
    yield 0.5
    h.klik(int(w * 0.115), int(v * RIJ_NAAM))
    yield 0.5
    yield from h.typ_tekst("Kim")
    h.druk('RET')
    yield 0.5
    h.schermafdruk("naamvraag_ingevuld")
    h.muis(int(w * 0.06), int(v * RIJ_OK))
    yield 0.5
    h.klik(int(w * 0.06), int(v * RIJ_OK))
    ok = yield from h.wacht_tot(lambda: m.voortgang.get("naam") == "Kim", 3)
    h.check("Eerste start: naam bewaard", ok, m.voortgang.get("naam"))
    h.check("Eerste start: naam en taal op schijf", op_schijf().get("naam") == "Kim" and op_schijf().get("taal") == "en")


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    h.check("Venster zichtbaar", h.venster_zichtbaar())
    if not m.voortgang.get("naam"):
        yield from eerste_start(m)
    elif m.voortgang.get("taal") == "en":
        yield from herstart(m)
    else:
        yield from hoofdrun(m)


h.draai(test)
