# SPDX-License-Identifier: GPL-3.0-or-later
"""GUI-test van de PoC (Bouwfase 0). Starten via poc/tests/draai_poc_test.ps1.

Blender draait met --enable-event-simulate: echte muis- en toetsenbordinvoer wordt dan
genegeerd, alleen gesimuleerde invoer telt. Het rapport komt in LEERPAD_POC_UITVOER.
"""

import json
import math
import os
import traceback
from pathlib import Path

import bpy

UITVOER = Path(os.environ["LEERPAD_POC_UITVOER"])
rapport = {"blender": bpy.app.version_string, "checks": [], "schermafdrukken": [], "fout": None}

# Toetsen die in stap 0 niets mogen doen: (naam, toets, modifiers, schermafdruk maken?)
SLUIPROUTES = [
    ("F3 (zoekmenu)", 'F3', {}, True),
    ("Spatie", 'SPACE', {}, True),
    ("Shift+A (Add-menu)", 'A', {"shift": True}, True),
    ("Tab (Edit Mode)", 'TAB', {}, False),
    ("N (Sidebar)", 'N', {}, False),
    ("T (Toolbar)", 'T', {}, False),
    ("Ctrl+Spatie (editor maximaliseren)", 'SPACE', {"ctrl": True}, False),
    ("Ctrl+Alt+Spatie (Focus Mode)", 'SPACE', {"ctrl": True, "alt": True}, False),
    ("Ctrl+, (Preferences)", 'COMMA', {"ctrl": True}, False),
    ("F4 (File-contextmenu)", 'F4', {}, False),
    ("F9 (laatste operatie aanpassen)", 'F9', {}, False),
    ("Z (shading-taartmenu)", 'Z', {}, False),
    ("` (aanzicht-taartmenu)", 'ACCENT_GRAVE', {}, False),
    ("Q (Quick Favorites)", 'Q', {}, False),
    ("Ctrl+N (nieuw bestand)", 'N', {"ctrl": True}, True),
    ("Ctrl+O (openen)", 'O', {"ctrl": True}, False),
    ("Ctrl+S (opslaan)", 'S', {"ctrl": True}, False),
    ("F12 (renderen)", 'F12', {}, False),
    ("Numpad 1 (vooraanzicht)", 'NUMPAD_1', {}, False),
    ("Numpad 5 (ortho/perspectief)", 'NUMPAD_5', {}, False),
    ("Home (alles in beeld)", 'HOME', {}, False),
    ("Ctrl+Page Up (andere workspace)", 'PAGE_UP', {"ctrl": True}, False),
    ("Shift+F5 (editortype wisselen)", 'F5', {"shift": True}, False),
    ("Ctrl+Z (undo)", 'Z', {"ctrl": True}, False),
    ("F1 (handleiding, internet)", 'F1', {}, False),
    ("F2 (hernoemen)", 'F2', {}, False),
]


def check(naam, ok, detail=None):
    rapport["checks"].append({"naam": naam, "ok": bool(ok), "detail": detail})
    print(("OK   " if ok else "FOUT ") + naam + ("" if detail is None else f"  [{detail}]"), flush=True)


def schrijf_rapport():
    rapport["samenvatting"] = {
        "geslaagd": sum(c["ok"] for c in rapport["checks"]),
        "mislukt": sum(not c["ok"] for c in rapport["checks"]),
    }
    (UITVOER / "rapport.json").write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")


def venster():
    return bpy.context.window_manager.windows[0]


def viewport():
    win = venster()
    area = next(a for a in win.screen.areas if a.type == 'VIEW_3D')
    region = next(r for r in area.regions if r.type == 'WINDOW')
    return win, area, region


def midden_viewport():
    _, area, _ = viewport()
    return area.x + area.width // 2, area.y + area.height // 2


def schermafdruk(naam):
    win, area, region = viewport()
    pad = UITVOER / f"{naam}.png"
    with bpy.context.temp_override(window=win, area=area, region=region):
        bpy.ops.screen.screenshot(filepath=str(pad))
    rapport["schermafdrukken"].append(pad.name)


def druk(toets, x=None, y=None, **modifiers):
    if x is None:
        x, y = midden_viewport()
    win = venster()
    win.event_simulate(type='MOUSEMOVE', value='NOTHING', x=x, y=y)
    win.event_simulate(type=toets, value='PRESS', x=x, y=y, **modifiers)
    win.event_simulate(type=toets, value='RELEASE', x=x, y=y, **modifiers)


def sleep_middelste_muisknop():
    win = venster()
    x, y = midden_viewport()
    win.event_simulate(type='MOUSEMOVE', value='NOTHING', x=x, y=y)
    win.event_simulate(type='MIDDLEMOUSE', value='PRESS', x=x, y=y)
    for i in range(1, 16):
        win.event_simulate(type='MOUSEMOVE', value='NOTHING', x=x + i * 15, y=y + i * 4)
    win.event_simulate(type='MIDDLEMOUSE', value='RELEASE', x=x + 225, y=y + 60)


def kijkrichting():
    _, area, _ = viewport()
    return area.spaces.active.region_3d.view_rotation.copy()


def hoek_tussen(q1, q2):
    return math.degrees(q1.rotation_difference(q2).angle)


def toestand_scherm():
    """Alles wat een sluiproute zou kunnen veranderen, als vergelijkbaar woordenboek."""
    win, area, _ = viewport()
    space = area.spaces.active
    r3d = space.region_3d
    return {
        "vensters": len(bpy.context.window_manager.windows),
        "workspace": win.workspace.name,
        "scherm_tijdelijk": win.screen.is_temporary,
        "editors": sorted(a.type for a in win.screen.areas),
        "regios": [space.show_region_header, space.show_region_toolbar,
                   space.show_region_ui, space.show_region_tool_header],
        "gizmo": space.show_gizmo,
        "statusbalk": win.screen.show_statusbar,
        "objecten": len(bpy.data.objects),
        "modale_operators": [op.bl_idname for op in win.modal_operators],
        "perspectief": r3d.view_perspective,
        "kijkafstand": round(r3d.view_distance, 4),
        "kijkpunt": [round(v, 4) for v in r3d.view_location],
        "kijkrichting": [round(v, 4) for v in r3d.view_rotation],
        "bestand": bpy.data.filepath,
    }


def verschil(voor, na):
    return {k: (voor[k], na[k]) for k in voor if voor[k] != na[k]}


def verloop():
    # Wachten tot de app-template klaar is met dichtzetten.
    while True:
        try:
            from poc_leerpad import sneltoetsen, stappen
        except ImportError:
            yield 0.2
            continue
        if stappen.toestand["klaar"]:
            break
        yield 0.2
    yield 1.5

    win, area, _ = viewport()
    space = area.spaces.active
    ov = space.overlay
    prefs = bpy.context.preferences

    # 1. Begintoestand
    check("Blender-versie is 5.2.3", tuple(bpy.app.version) == (5, 2, 3), bpy.app.version_string)
    gebruikersmap = Path(bpy.utils.resource_path('USER')).resolve()
    check("Gebruikersmap is geïsoleerd", gebruikersmap == Path(os.environ["BLENDER_USER_RESOURCES"]).resolve(),
          str(gebruikersmap))
    tempmap = Path(bpy.app.tempdir).resolve()
    check("Tijdelijke map ligt binnen de eigen gebruikersmap (niet in %TEMP%)",
          Path(os.environ["TEMP"]).resolve() in tempmap.parents, str(tempmap))
    check("Eén venster", len(bpy.context.window_manager.windows) == 1)
    check("Alleen een 3D-viewport", [a.type for a in win.screen.areas] == ['VIEW_3D'],
          [a.type for a in win.screen.areas])
    check("Statusbalk verborgen", not win.screen.show_statusbar)
    regio_props = {naam: getattr(space, naam) for naam in (
        "show_region_header", "show_region_toolbar", "show_region_ui",
        "show_region_tool_header", "show_region_hud")}
    rapport["viewport_regios"] = [
        {"type": r.type, "x": r.x, "y": r.y, "breedte": r.width, "hoogte": r.height} for r in area.regions]
    check("Header, Toolbar, Sidebar, Tool Settings en HUD verborgen (eigenschappen)",
          not any(regio_props.values()), {k: v for k, v in regio_props.items() if v} or None)
    zichtbaar = [r.type for r in area.regions if r.type != 'WINDOW' and r.width > 1 and r.height > 1]
    check("Geen enkele viewport-regio zichtbaar behalve de 3D-weergave zelf (gemeten)", not zichtbaar,
          zichtbaar or None)
    check("Alle gizmo's uit (ook navigatie)", not space.show_gizmo)
    check("Grid aan, assen/cursor/tekst uit",
          ov.show_floor and not any((ov.show_axis_x, ov.show_axis_y, ov.show_axis_z,
                                     ov.show_cursor, ov.show_text, ov.show_stats)))
    check("Scene is leeg", len(bpy.data.objects) == 0, len(bpy.data.objects))
    check("Voorkeuren: niet opslaan, geen splash, geen opslagvraag",
          not prefs.use_preferences_save and not prefs.view.show_splash and not prefs.view.use_save_prompt)
    check("App-vlaggen: geen hoeken splitsen, randen verslepen of regio-pijltjes",
          not any((prefs.apps.show_corner_split, prefs.apps.show_edge_resize,
                   prefs.apps.show_regions_visibility_toggle)))
    check("Topbar vervangen door leerpadbalk",
          not hasattr(bpy.types, "TOPBAR_HT_upper_bar") and hasattr(bpy.types, "LEERPAD_HT_balk"))

    totaal = sum(len(km.keymap_items) for km in bpy.context.window_manager.keyconfigs.user.keymaps)
    actief = sneltoetsen.actieve_items()
    rapport["sneltoetsen_totaal"] = totaal
    rapport["actieve_sneltoetsen_stap0"] = actief
    check(f"Stap 0: geen enkele niet-modale sneltoets actief (van {totaal} in totaal)", not actief,
          f"{len(actief)} actief")
    schermafdruk("01_start")

    # 2. Sluiproutes in stap 0
    for naam, toets, modifiers, foto in SLUIPROUTES:
        voor = toestand_scherm()
        druk(toets, **modifiers)
        yield 0.5
        if foto:
            schermafdruk("sluiproute_" + toets.lower() + ("_" + "_".join(modifiers) if modifiers else ""))
        druk('ESC')
        yield 0.3
        na = toestand_scherm()
        check(f"Stap 0 · {naam}: niets veranderd", voor == na, verschil(voor, na) or None)

    for naam, x, y in (
        ("Rechtermuisknop in de viewport", *midden_viewport()),
        ("Rechtermuisknop op de leerpadbalk", 200, win.height - 10),
        ("Rechtermuisknop rechts op de leerpadbalk", win.width - 60, win.height - 10),
    ):
        voor = toestand_scherm()
        druk('RIGHTMOUSE', x=x, y=y)
        yield 0.5
        schermafdruk("sluiproute_rmb_" + str(len(rapport["schermafdrukken"])))
        druk('ESC', x=x, y=y)
        yield 0.3
        na = toestand_scherm()
        check(f"Stap 0 · {naam}: niets veranderd", voor == na, verschil(voor, na) or None)

    q0 = kijkrichting()
    sleep_middelste_muisknop()
    yield 1.0
    hoek = hoek_tussen(q0, kijkrichting())
    check("Stap 0 · slepen met middelste muisknop draait NIET", hoek < 0.5, f"{hoek:.1f}°")

    # Positieve controle van de meetmethode: zet F3 bewust even open. Dan móét er een
    # zoekmenu verschijnen, en móét de schermafdruk verschillen van 01_start.
    sneltoetsen.pas_whitelist_toe({("Window", "wm.search_menu")})
    yield 0.5
    druk('F3')
    yield 0.8
    schermafdruk("controle_f3_bewust_open")
    druk('ESC')
    yield 0.5
    sneltoetsen.pas_whitelist_toe(stappen.ontgrendeld()[0])
    yield 0.5
    check("Controle: na herstel van de whitelist weer 0 actieve sneltoetsen", not sneltoetsen.actieve_items())

    # Knop "Ontgrendel volgende stap": positie gemeten in 01_start.png (bij deze UI-schaal).
    knop_x, knop_y = 540, win.height - 15

    # Rechtsklik op een knop opent in Blender een contextmenu dat in C wordt getekend
    # (niet via een keymap). Vastleggen wat er dan gebeurt.
    voor = toestand_scherm()
    druk('RIGHTMOUSE', x=knop_x, y=knop_y)
    yield 0.6
    schermafdruk("sluiproute_rmb_op_knop")
    druk('ESC', x=knop_x, y=knop_y)
    yield 0.4
    check("Stap 0 · Rechtermuisknop op een knop van de leerpadbalk: niets veranderd",
          voor == toestand_scherm())

    # 3. Eén stap ontgrendelen met een echte (gesimuleerde) klik op de knop
    druk('LEFTMOUSE', x=knop_x, y=knop_y)
    yield 1.0
    check("Klik op 'Ontgrendel volgende stap' zet de PoC op stap 1", stappen.toestand["stap"] == 1,
          stappen.toestand["stap"])
    actief = sneltoetsen.actieve_items()
    rapport["actieve_sneltoetsen_stap1"] = actief
    check("Stap 1: alleen view3d.rotate actief",
          actief and {(a["keymap"], a["operator"]) for a in actief} == {("3D View", "view3d.rotate")},
          sorted({f'{a["keymap"]}/{a["operator"]}/{a["toets"]}' for a in actief}))
    check("Stap 1: X-as zichtbaar, Y en Z niet", ov.show_axis_x and not ov.show_axis_y and not ov.show_axis_z)
    schermafdruk("02_stap1_x_as")

    q0 = kijkrichting()
    sleep_middelste_muisknop()
    yield 1.0
    hoek = hoek_tussen(q0, kijkrichting())
    check("Stap 1 · slepen met middelste muisknop draait WEL", hoek > 5, f"{hoek:.1f}°")
    schermafdruk("03_stap1_gedraaid")

    voor = toestand_scherm()
    druk('F3')
    yield 0.5
    schermafdruk("04_stap1_f3")
    druk('ESC')
    yield 0.3
    check("Stap 1 · F3 nog steeds dicht", voor == toestand_scherm())

    # 4. Terug naar stap 0: weer dicht
    with bpy.context.temp_override(window=win, area=area):
        bpy.ops.leerpad.poc_terug()
    yield 1.0
    actief = sneltoetsen.actieve_items()
    check("Terug naar stap 0: weer geen sneltoets actief", not actief, f"{len(actief)} actief")
    q0 = kijkrichting()
    sleep_middelste_muisknop()
    yield 1.0
    hoek = hoek_tussen(q0, kijkrichting())
    check("Terug naar stap 0 · middelste muisknop draait weer NIET", hoek < 0.5, f"{hoek:.1f}°")
    check("Terug naar stap 0 · X-as weer verborgen", not ov.show_axis_x)

    # 5. Als laatste: Ctrl+Q mag Blender niet afsluiten.
    schrijf_rapport()
    druk('Q', ctrl=True)
    yield 1.5
    check("Ctrl+Q (afsluiten) doet niets", True)
    schrijf_rapport()
    afsluiten()


def afsluiten():
    win = venster()
    with bpy.context.temp_override(window=win):
        bpy.ops.wm.quit_blender()


_verloop = verloop()


def _volgende():
    try:
        return next(_verloop)
    except StopIteration:
        return None
    except Exception:
        rapport["fout"] = traceback.format_exc()
        print(rapport["fout"], flush=True)
        schrijf_rapport()
        afsluiten()
        return None


bpy.app.timers.register(_volgende, first_interval=1.0)
