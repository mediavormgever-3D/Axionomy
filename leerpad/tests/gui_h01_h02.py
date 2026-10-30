# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H01 en H02: speelt beide hoofdstukken van begin tot eind.

Waar het kan met gesimuleerde muis en toetsen (draaien, zoomen, schuiven, selecteren, de
verplaatspijlen, G, X, Ctrl+Z, Esc). Waar een precieze kijkrichting nodig is (de assen),
zet de test het beeld direct; dat test de controle en het verloop, niet de muis.
Na elke stap: de actieve sneltoetsen moeten precies de whitelist zijn.
"""

import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Euler, Quaternion, Vector  # noqa: E402

import gui_hulp as h  # noqa: E402

AS = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}

SLUIPROUTES = [
    ("F3 (zoekmenu)", "F3", {}), ("Spatie", "SPACE", {}), ("Shift+A (Add)", "A", {"shift": True}),
    ("Tab (Edit Mode)", "TAB", {}), ("N (Sidebar)", "N", {}), ("T (Toolbar)", "T", {}),
    ("Ctrl+Spatie", "SPACE", {"ctrl": True}), ("Ctrl+Alt+Spatie", "SPACE", {"ctrl": True, "alt": True}),
    ("Ctrl+, (Preferences)", "COMMA", {"ctrl": True}), ("F4", "F4", {}), ("F2", "F2", {}),
    ("A (alles selecteren)", "A", {}), ("X (verwijderen)", "X", {}), ("Delete", "DEL", {}),
    ("G", "G", {}), ("R", "R", {}), ("S", "S", {}), ("H (verbergen)", "H", {}), ("M", "M", {}),
    ("I (keyframe)", "I", {}), ("Ctrl+S", "S", {"ctrl": True}), ("Ctrl+O", "O", {"ctrl": True}),
    ("Ctrl+N", "N", {"ctrl": True}), ("Ctrl+Z", "Z", {"ctrl": True}), ("Home", "HOME", {}),
    ("Numpad 1", "NUMPAD_1", {}), ("Numpad 5", "NUMPAD_5", {}), ("` (aanzichten)", "ACCENT_GRAVE", {}),
    ("Q (Quick Favorites)", "Q", {}), ("Shift+F1", "F1", {"shift": True}), ("Ctrl+Q (afsluiten)", "Q", {"ctrl": True}),
]


def M():
    return h.motor()


def stap_id():
    return M().stap["id"] if M().stap else None


def rv3d():
    return h.viewport()[2].region_3d


def kubus():
    return bpy.data.objects.get("Cube")


def wacht_op_stap(sid, les=None, max_s=10):
    ok = yield from h.wacht_tot(lambda: M().modus == "stap" and stap_id() == sid
                                and (les is None or M().les["id"] == les), max_s)
    return ok


def op(naam, **kwargs):
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        getattr(bpy.ops.leerpad, naam)(**kwargs)


def audit(naam):
    from leerpad.engine import sneltoetsen
    actief = sneltoetsen.actieve_items()
    toetsen = M().interface.toetsen

    def past(item, t):
        kms = t["keymap"] if isinstance(t["keymap"], list) else [t["keymap"]]
        return (item["keymap"] in kms and item["operator"] == t["operator"]
                and ("toets" not in t or item["toets"] == t["toets"])
                and ("waarde" not in t or item["waarde"] == t["waarde"])
                and (t.get("elke_modifier")
                     or all(item[mod] == (1 if t.get(mod) else 0) for mod in ("shift", "ctrl", "alt"))))

    teveel = [a for a in actief if not any(past(a, t) for t in toetsen)]
    ontbreekt = [t for t in toetsen if not any(past(a, t) for a in actief)]
    h.check(f"{naam}: sneltoetsen precies volgens whitelist ({len(actief)} actief)",
            not teveel and not ontbreekt, f"teveel={teveel[:3]} ontbreekt={ontbreekt[:3]}")


def toestand():
    area, region, space = h.viewport()
    r = space.region_3d
    w = h.venster()
    return (len(w.screen.areas), tuple(reg.width for reg in area.regions), w.screen.show_statusbar,
            tuple(round(v, 5) for v in r.view_rotation), round(r.view_distance, 5),
            tuple(round(v, 5) for v in r.view_location), len(w.scene.objects),
            tuple((o.name, o.select_get(), tuple(round(v, 4) for v in o.location)) for o in w.scene.objects),
            tuple(o.bl_idname for o in w.modal_operators))


def pixels(naam):
    h.schermafdruk(naam)
    beeld = bpy.data.images.load(str(h.UITVOER / f"{naam}.png"), check_existing=False)
    data = np.empty(len(beeld.pixels), np.float32)
    beeld.pixels.foreach_get(data)
    bpy.data.images.remove(beeld)
    return data


def sleep_pijl(as_, meters):
    """Sleep de pijl van de Move gizmo. Probeert een paar afstanden vanaf het midden."""
    obj = kubus()
    begin = obj.location.copy()
    p0, p1 = Vector(h.scherm(begin)), Vector(h.scherm(begin + AS[as_]))
    richting, per_meter = (p1 - p0).normalized(), (p1 - p0).length
    schaal = bpy.context.preferences.system.dpi / 72
    grootte = bpy.context.preferences.view.gizmo_size * schaal
    i = "XYZ".index(as_)
    for f in (0.45, 0.35, 0.6, 0.75):
        start = p0 + richting * grootte * f
        yield from h.sleep(start, start + richting * per_meter * meters, knop='LEFTMOUSE')
        yield 0.5
        if abs(kubus().location[i] - begin[i]) > 0.5:
            return f
    return None


def test():
    m = M()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart zonder fouten in de lessen", ok and not m.fouten, m.fouten[:3])
    h.check("Naam komt uit de voortgang (geen naamvraag)", m.voortgang.get("naam") == "Test Student")
    h.check("H01 begint met de demo", m.modus == "demo" and m.les["id"] == "h01-ruimte", m.modus)

    # --- isolatie en interface ------------------------------------------------------------
    gebruikersmap = Path(bpy.utils.resource_path('USER')).resolve()
    h.check("Gebruikersmap is geïsoleerd", gebruikersmap == Path(os.environ["BLENDER_USER_RESOURCES"]).resolve(), gebruikersmap)
    tempmap = Path(bpy.app.tempdir).resolve()
    h.check("Tijdelijke map binnen de eigen gebruikersmap", Path(os.environ["TEMP"]).resolve() in tempmap.parents, tempmap)
    w = h.venster()
    area, region, space = h.viewport()
    h.check("Alleen een 3D-viewport", [a.type for a in w.screen.areas] == ['VIEW_3D'])
    h.check("Statusbalk, header, toolbar, sidebar verborgen",
            not w.screen.show_statusbar and not space.show_region_header and not space.show_region_toolbar
            and not space.show_region_ui and not space.show_region_tool_header)
    h.check("Topbar vervangen door de leerpadbalk",
            not hasattr(bpy.types, "TOPBAR_HT_upper_bar") and hasattr(bpy.types, "LEERPAD_HT_balk"))
    prefs = bpy.context.preferences
    h.check("Voorkeuren: niet opslaan, geen splash", not prefs.use_preferences_save and not prefs.view.show_splash)

    yield 2.0
    h.schermafdruk("h01_00_demo")
    h.toets('ESC')
    ok = yield from wacht_op_stap("welkom")
    h.check("Esc slaat de demo over", ok, m.modus)
    h.check("Demo ruimt zichzelf op (scene leeg, geen lijnen)", len(w.scene.objects) == 0 and not m.markeringen())
    audit("H01 welkom")

    # --- H01 ------------------------------------------------------------------------------
    op("verder")
    yield 0.4
    h.check("Verder telt pas na de leestijd", stap_id() == "welkom")
    ok = yield from wacht_op_stap("draaien")
    h.check("Welkom ▸ Verder ▸ Draaien", ok)
    audit("H01 draaien")
    h.check("X-as nog niet zichtbaar", not space.overlay.show_axis_x)

    # Sluiproutes: in stap Draaien mag alleen de middelste muisknop iets doen.
    m.verberg_tekst = True
    yield 0.5
    voor_pixels, voor = pixels("h01_sluip_voor"), toestand()
    for _, type_, mods in SLUIPROUTES:
        h.toets(type_, **mods)
        yield 0.15
    h.wiel(True, 3)
    cx, cy = h.midden()
    yield from h.sleep((cx, cy), (cx + 200, cy), shift=True)
    yield from h.sleep((cx - 200, cy - 100), (cx + 200, cy + 100), knop='LEFTMOUSE')
    h.klik(cx, cy, 'RIGHTMOUSE')
    yield 0.8
    na = toestand()
    # Een schermafdruk is soms verschoven (leesfout, gemeten); dan nog een keer.
    for poging in range(3):
        na_pixels = pixels(f"h01_sluip_na{poging}")
        verschil = int(np.count_nonzero(np.abs(voor_pixels - na_pixels) > 1e-3)) if voor_pixels.shape == na_pixels.shape else -1
        if verschil == 0:
            break
        yield 0.5
    h.check("Venster zichtbaar tijdens de test (schermafdruk niet zwart)", float(voor_pixels.std()) > 0.01,
            "Was het Blender-venster bedekt of geminimaliseerd? Dan zijn pixeltests niet te meten.")
    h.check(f"Draaien: {len(SLUIPROUTES) + 4} sluiproutes doen niets (toestand)", voor == na, f"{voor} ≠ {na}" if voor != na else "")
    h.check("Draaien: sluiproutes doen niets (pixels)", verschil == 0, f"{verschil} pixels anders")
    m.verberg_tekst = False

    d0 = rv3d().view_rotation.copy()
    yield from h.sleep((cx, cy), (cx + 350, cy))
    yield 0.3
    h.check("Positieve controle: slepen met de middelste muisknop draait wél",
            math.degrees(d0.rotation_difference(rv3d().view_rotation).angle) > 20)
    ok = yield from wacht_op_stap("onderkant")
    h.check("Draaien ▸ Onderkant", ok)

    # Welke kant op slepen kijkt van onder? (voor de tekst)
    from leerpad.engine.predicaten import Kijk
    z0 = Kijk.van(rv3d()).oog.z
    yield from h.sleep((cx, cy), (cx, cy + 80))
    yield 0.3
    omhoog_verlaagt = Kijk.van(rv3d()).oog.z < z0
    h.check(f"Richting gemeten: muis omhoog slepen = beeld van {'onderen' if omhoog_verlaagt else 'boven'}", True)
    for _ in range(6):
        if Kijk.van(rv3d()).oog.z < -0.5:
            break
        dy = 150 if omhoog_verlaagt else -150
        yield from h.sleep((cx, cy), (cx, cy + dy))
        yield 0.3
    ok = yield from wacht_op_stap("zoomen")
    h.check("Onderkant ▸ Zoomen (eerst onder het grid door gedraaid)", ok, Kijk.van(rv3d()).oog.z)
    audit("H01 zoomen")

    l0 = rv3d().view_location.copy()
    yield from h.sleep((cx, cy), (cx + 200, cy), shift=True)
    yield 0.3
    h.check("Schuiven werkt nog niet tijdens Zoomen", (rv3d().view_location - l0).length < 1e-4)
    h.wiel(True, 6)
    ok = yield from wacht_op_stap("schuiven")
    h.check("Zoomen ▸ Schuiven (scrollwiel)", ok)
    audit("H01 schuiven")
    h.check("Knop Beginbeeld nog niet zichtbaar", "beginbeeld" not in m.interface.knoppen)
    yield from h.sleep((cx - 300, cy), (cx + 300, cy + 100), shift=True)
    ok = yield from wacht_op_stap("beginbeeld")
    h.check("Schuiven ▸ Beginbeeld (Shift + middelste muisknop)", ok)
    h.check("Knop Beginbeeld nu zichtbaar", "beginbeeld" in m.interface.knoppen)
    op("beginbeeld")
    ok = yield from wacht_op_stap("x-as")
    h.check("Beginbeeld ▸ X-as", ok)
    h.check("Beginbeeld zet het beeld terug", abs(rv3d().view_distance - 15) < 1e-3 and rv3d().view_location.length < 1e-4)
    h.check("X-as zichtbaar, Y en Z nog niet",
            space.overlay.show_axis_x and not space.overlay.show_axis_y and not space.overlay.show_axis_z)

    rv3d().view_rotation = Euler((math.radians(90), 0, 0)).to_quaternion()
    ok = yield from wacht_op_stap("y-as")
    h.check("X-as ▸ Y-as (vooraanzicht: X loopt horizontaal)", ok)
    yield 2.0
    h.check("Y-as is niet al goed door het vooraanzicht", stap_id() == "y-as")
    rv3d().view_rotation = Euler((math.radians(90), 0, math.radians(90))).to_quaternion()
    ok = yield from wacht_op_stap("z-as")
    h.check("Y-as ▸ Z-as (zijaanzicht: Y loopt horizontaal)", ok)
    rv3d().view_rotation = Quaternion((1, 0, 0, 0))
    ok = yield from wacht_op_stap("oorsprong")
    h.check("Z-as ▸ Oorsprong (bovenaanzicht)", ok)
    h.check("Oorsprong wordt aangewezen", any(mk["soort"] == "punt" for mk in m.markeringen()))
    op("beginbeeld")
    h.wiel(True, 7)
    ok = yield from wacht_op_stap("eindopdracht")
    h.check("Oorsprong ▸ Eindopdracht (Beginbeeld + inzoomen)", ok, round(rv3d().view_distance, 2))
    yield 1.0
    h.schermafdruk("h01_eindopdracht")
    for punt in ([4, 3, 2], [-5, 2, 3], [2, -4, 1]):
        rv3d().view_location = Vector(punt)
        rv3d().view_distance = 4.0
        yield 0.4
    _, region, _ = h.viewport()
    h.check("Drie stippen bekeken", m.omg.geheugen.get("bekeken") == {0, 1, 2},
            f"{m.omg.geheugen.get('bekeken')}, viewport {region.width}×{region.height}")
    ok = yield from wacht_op_stap("terugblik")
    h.check("Eindopdracht ▸ Terugblik", ok)
    from leerpad.engine import kaart
    h.check("Eindbeeld H01 bewaard", kaart.eindbeeld_pad("h01-ruimte").exists())
    yield 1.0
    h.schermafdruk("h01_terugblik")
    op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h02-kubus", 15)
    h.check("Terugblik ▸ H02", ok)
    kaarten = sorted((h.UITVOER / "afbeeldingen").glob("*H01*.png"))
    h.check("Voortgangskaart H01 gemaakt", len(kaarten) == 1, [k.name for k in kaarten])
    h.check("H01 voltooid in de voortgang", m.voortgang["hoofdstukken"]["h01-ruimte"]["status"] == "klaar")

    # --- H02 ------------------------------------------------------------------------------
    h.check("H02 begint met de demo", m.modus == "demo")
    yield 4.5
    h.schermafdruk("h02_00_demo")
    ok = yield from wacht_op_stap("object", "h02-kubus", 20)
    h.check("Demo H02 loopt af ▸ Object", ok)
    h.check("Demo opgeruimd; alleen Cube in de scene", [o.name for o in w.scene.objects] == ["Cube"],
            [o.name for o in w.scene.objects])
    h.check("Cube niet geselecteerd", not kubus().select_get())
    audit("H02 object")
    yield from h.sleep((cx, cy), (cx + 500, cy))
    ok = yield from wacht_op_stap("selecteren")
    h.check("Object ▸ Selecteren (rond de kubus gedraaid)", ok)
    audit("H02 selecteren")
    plek = h.scherm(kubus().location)
    h.toets('LEFTMOUSE', shift=True, plek=plek)
    yield 0.3
    h.check("Shift-klik doet nog niets", not kubus().select_get())
    h.klik(*plek)
    ok = yield from wacht_op_stap("rode-pijl")
    h.check("Selecteren ▸ Rode pijl (klik op de kubus)", ok and kubus().select_get())
    audit("H02 rode pijl")
    h.check("Move gizmo zichtbaar", space.show_gizmo and space.show_gizmo_object_translate)

    # Reset stap: verkeerd verplaatsen en terugzetten.
    begin = kubus().location.copy()
    kubus().location.y += 0.7
    yield 0.3
    op("reset_stap")
    yield 1.0
    ok = yield from wacht_op_stap("rode-pijl")
    h.check("Reset stap: kubus terug op zijn beginplek", ok and (kubus().location - begin).length < 1e-4, tuple(kubus().location))
    h.check("Reset stap: geteld in de voortgang", m.voortgang["hoofdstukken"]["h02-kubus"]["resets"] == 1)
    h.check("Reset stap: interface nog steeds dicht", [a.type for a in w.screen.areas] == ['VIEW_3D'] and not space.show_region_header)
    audit("H02 na reset")

    op("beginbeeld")  # na het rondkijken overlappen de pijlen soms op het scherm
    yield 0.3
    if not h.check("Venster zichtbaar bij de pijl-stap (anders werkt gizmo-aanwijzen niet)", h.venster_zichtbaar("h02_na_reset"),
                   "Het testvenster was bedekt; laat het zichtbaar tijdens de test."):
        return
    f = yield from sleep_pijl("X", 2.0)
    h.check("Rode pijl slepen verplaatst langs X", f is not None, f"op {f} × gizmo-grootte")
    ok = yield from wacht_op_stap("omhoog")
    h.check("Rode pijl ▸ Omhoog", ok, tuple(round(v, 2) for v in kubus().location))
    op("beginbeeld")
    yield 0.3
    f = yield from sleep_pijl("Z", 1.6)
    ok = yield from wacht_op_stap("ongedaan-maken")
    h.check("Omhoog ▸ Ongedaan maken (blauwe pijl)", ok, tuple(round(v, 2) for v in kubus().location))
    z_hoog = kubus().location.z
    h.muis(cx, cy)
    h.druk('Z', ctrl=True)
    ok = yield from wacht_op_stap("g-vrij")
    h.check("Ctrl+Z ▸ G vrij", ok)
    h.check("Ctrl+Z zette de kubus terug omlaag", kubus().location.z < z_hoog - 0.5, round(kubus().location.z, 2))
    audit("H02 G vrij")
    h.check("Pijlen tijdelijk weg tijdens G-oefening", not space.show_gizmo_object_translate)

    if not kubus().select_get():
        h.klik(*h.scherm(kubus().location))
        yield 0.3
    h.muis(cx, cy)
    h.druk('G')
    yield 0.2
    h.muis(cx + 180, cy + 140)
    yield 0.2
    h.klik(cx + 180, cy + 140)
    ok = yield from wacht_op_stap("annuleren")
    h.check("G + muis + klik ▸ Annuleren", ok)
    voor_g = kubus().location.copy()
    h.muis(cx, cy)
    h.druk('G')
    yield 0.2
    h.muis(cx - 150, cy + 50)
    yield 0.3
    h.druk('RIGHTMOUSE')
    ok = yield from wacht_op_stap("g-as")
    h.check("G + rechtermuisknop ▸ G langs één as", ok)
    h.check("Annuleren zette de kubus terug", (kubus().location - voor_g).length < 1e-4)

    h.muis(cx, cy)
    h.druk('G')
    yield 0.1
    h.druk('X')
    yield 0.1
    yield from h.typ("2")
    h.druk('RET')
    ok = yield from wacht_op_stap("eindopdracht")
    h.check("G, X, 2, Enter ▸ Eindopdracht", ok, tuple(round(v, 2) for v in kubus().location))
    h.check("Pijlen weer terug bij de eindopdracht", space.show_gizmo_object_translate)
    yield 1.0
    h.schermafdruk("h02_eindopdracht")
    doel = Vector((3, 2, 1))
    for as_ in "XYZ":
        delta = round(doel["XYZ".index(as_)] - kubus().location["XYZ".index(as_)], 3)
        if abs(delta) < 1e-3:
            continue
        h.muis(cx, cy)
        h.druk('G')
        yield 0.1
        h.druk(as_)
        yield 0.1
        yield from h.typ(f"{delta:g}")
        h.druk('RET')
        yield 0.4
    ok = yield from wacht_op_stap("terugblik", "h02-kubus")
    h.check("Kubus in het spookvak ▸ Terugblik", ok, tuple(round(v, 2) for v in kubus().location))
    h.check("Eindbeeld H02 bewaard", kaart.eindbeeld_pad("h02-kubus").exists())

    # Vrij spelen en terug.
    op("vrij_spelen")
    yield 0.5
    h.check("Vrij spelen: aparte modus met schone scene", m.modus == "vrij" and kubus().location.length < 1e-4)
    audit("H02 vrij spelen")
    op("terug_naar_leerpad")
    ok = yield from wacht_op_stap("terugblik", "h02-kubus")
    h.check("Terug naar leerpad: zelfde stap, kubus weer in het spookvak", ok and (kubus().location - doel).length < 0.25,
            tuple(round(v, 2) for v in kubus().location))
    yield 1.0
    h.schermafdruk("h02_terugblik")
    op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h03-standpunten", 15)
    h.check("Terugblik ▸ H03", ok, m.modus)
    kaarten = sorted((h.UITVOER / "afbeeldingen").glob("*H02*.png"))
    h.check("Voortgangskaart H02 gemaakt", len(kaarten) == 1, [k.name for k in kaarten])

    from leerpad.engine import voortgang
    data, melding = voortgang.laad()
    h.check("Voortgang op schijf: beide hoofdstukken klaar",
            all(data["hoofdstukken"][i]["status"] == "klaar" for i in ("h01-ruimte", "h02-kubus")) and melding is None)
    h.check("Alles ontgrendeld wat H01 en H02 leren", len(data["ontgrendeld"]) == 11, data["ontgrendeld"])
    h.check("Hints en tijd bijgehouden", data["hoofdstukken"]["h01-ruimte"]["seconden"] > 10)

    h.toets('ESC')  # demo van H03 overslaan
    yield from wacht_op_stap("schuin", "h03-standpunten")
    op("vorig_hoofdstuk")
    ok = yield from wacht_op_stap("object", "h02-kubus")
    h.check("Vorig hoofdstuk ▸ H02, zonder demo", ok, m.modus)
    audit("H02 opnieuw (alles blijft open)")
    h.check("Bij herhalen blijven de assen zichtbaar", space.overlay.show_axis_z)


h.draai(test)
