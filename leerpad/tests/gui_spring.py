# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest knop Hoofdstukken (D-61): springen geeft precies de interface van dat hoofdstuk.

Vooruit moet alles van de hoofdstukken ervoor open zijn, ook als de student die nooit deed; terug
moet het latere weer dicht. Editors worden dus in één keer gemaakt én gesloten.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402


def soorten():
    return sorted(a.ui_type for a in h.venster().screen.areas if a.type not in {'VIEW_3D', 'TOPBAR', 'STATUSBAR'})


def spring(les_id):
    m = h.motor()
    h.op("spring_naar", hoofdstuk=les_id)
    ok = yield from h.wacht_tot(lambda: m.les["id"] == les_id and m.modus in ("demo", "stap"), 10)
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    yield 1.0  # de indeling is net veranderd; direct daarna kloppen de maten nog niet
    return ok


def verwacht(m, les_id):
    i = [les["id"] for les in m.lessen].index(les_id)
    eerste = m.lessen[i]["stappen"][0].get("nieuw")  # stap 1 mag zelf iets nieuws openen
    return set(m.nieuw_tot(i)) | ({eerste} if eerste else set())


def controle(naam, les_id, editors):
    m = h.motor()
    h.check(f"{naam}: staat in {les_id}, stap 1", m.les["id"] == les_id and m.stap_i == 0, (m.les["id"], m.stap_i))
    h.check(f"{naam}: precies wat een student daar kent", set(m.voortgang["ontgrendeld"]) == verwacht(m, les_id))
    h.check(f"{naam}: editors kloppen", soorten() == sorted(editors), soorten())
    h.audit(naam)
    h.schermafdruk(naam.lower().replace(" ", "_"))


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    h.check("Venster zichtbaar", h.venster_zichtbaar())
    h.check("Menu Hoofdstukken bestaat", hasattr(bpy.types, "LEERPAD_MT_hoofdstukken"))
    h.check("Elk hoofdstuk valt in een leerfase",
            all(any(f["van"] <= les["nummer"] <= f["tot"] for f in m.leerfasen) for les in m.lessen))

    # Het menu openen werkt ook tijdens een demo en sluit met Esc
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.call_menu(name="LEERPAD_MT_hoofdstukken")
    yield 0.8
    h.schermafdruk("menu_hoofdstukken")
    h.druk('ESC')
    yield 0.5

    ok = yield from spring("h31-shader-editor")
    h.check("Vooruit van H01 naar H31", ok)
    controle("Naar H31", "h31-shader-editor", ["OUTLINER", "PROPERTIES", "TIMELINE", "ShaderNodeTree"])
    h.check("H31: H30 staat niet als klaar in de voortgang",
            m.voortgang["hoofdstukken"].get("h30-glans-en-metaal", {}).get("status") != "klaar")

    ok = yield from spring("h04-draaien")
    h.check("Terug van H31 naar H04", ok)
    controle("Naar H04", "h04-draaien", [])
    area, _, _ = h.viewport()
    h.check("H04: de viewport is weer het hele venster", area.width >= window.width - 10, (area.width, window.width))
    h.check("H04: camera-knoppen weer uit", not bpy.context.preferences.view.show_navigate_ui)

    # Na de sprong gewoon verder spelen: de eerste stap van H04 reageert op de echte muis
    stap = m.stap["id"]
    yield from h.klik_object("Arrow" if h.object_("Arrow") else m.les["beginscene"][0]["naam"])
    ok = yield from h.wacht_tot(lambda: m.stap and m.stap["id"] != stap, 5)
    h.check("H04: de eerste stap reageert nog op een klik", ok, m.stap["id"] if m.stap else None)

    ok = yield from spring("h22-modifiers")
    h.check("Vooruit naar H22", ok)
    controle("Naar H22", "h22-modifiers", ["OUTLINER", "PROPERTIES"])

    ok = yield from spring("h28-eerste-animatie")
    h.check("Vooruit naar H28", ok)
    controle("Naar H28", "h28-eerste-animatie", ["OUTLINER", "PROPERTIES", "TIMELINE"])

    ok = yield from spring("h01-ruimte")
    h.check("Helemaal terug naar H01", ok)
    controle("Naar H01", "h01-ruimte", [])

    laatste = m.lessen[-1]["id"]
    ok = yield from spring(laatste)
    h.check(f"Vooruit naar het laatste hoofdstuk ({laatste})", ok)
    h.audit("Laatste hoofdstuk")
    h.schermafdruk("naar_laatste")


h.draai(test)
