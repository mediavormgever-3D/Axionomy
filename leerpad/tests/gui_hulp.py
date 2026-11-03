# SPDX-License-Identifier: GPL-3.0-or-later
"""Hulp voor GUI-tests: gesimuleerde invoer, wachten, controles en het rapport.

Een test is een generator: `yield seconden` wacht zo lang (Blender blijft tekenen), daarna
gaat de test verder. Zo kan de test zien wat de motor doet na echte gebeurtenissen.
"""

import json
import os
import time
import traceback
from pathlib import Path

import bpy

UITVOER = Path(os.environ["LEERPAD_TEST_UITVOER"])

controles = []


def check(naam, ok, detail=""):
    controles.append({"naam": naam, "ok": bool(ok), "detail": str(detail)[:300]})
    print(("OK   " if ok else "FOUT ") + naam + (f"  [{detail}]" if detail else ""), flush=True)
    return ok


def venster():
    return bpy.context.window_manager.windows[0]


def viewport():
    from leerpad.engine.onthulling import viewport as vp
    return vp(venster())


def motor():
    from leerpad.engine.motor import M
    return M


def schermafdruk(naam):
    window = venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.screen.screenshot(filepath=str(UITVOER / f"{naam}.png"), check_existing=False)


# --- invoer (coördinaten in het venster, onderaan = 0) -------------------------------------

_laatste = [0, 0]


def _event(type_, value, x, y, shift=False, ctrl=False, alt=False, unicode=None):
    kwargs = dict(shift=shift, ctrl=ctrl, alt=alt)
    if unicode is not None:
        kwargs["unicode"] = unicode
    _laatste[:] = [int(x), int(y)]
    venster().event_simulate(type=type_, value=value, x=int(x), y=int(y), **kwargs)


def druk(type_, shift=False, ctrl=False, alt=False):
    """Toets indrukken en loslaten waar de muis nu staat (zonder muisbeweging, bijv. tijdens G)."""
    x, y = _laatste
    _event(type_, 'PRESS', x, y, shift, ctrl, alt)
    _event(type_, 'RELEASE', x, y, shift, ctrl, alt)


_CIJFERS = {"-": "MINUS", ".": "PERIOD", **{str(i): n for i, n in enumerate(
    ("ZERO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"))}}


def typ(tekst):
    """Een getal intypen (bijv. tijdens G: '-1.5'): `yield from h.typ(...)`, in typtempo."""
    # Blender leest cijfers tijdens G uit het getypte teken (unicode), niet uit de toetscode (gemeten).
    for teken in tekst:
        x, y = _laatste
        _event(_CIJFERS[teken], 'PRESS', x, y, unicode=teken)
        _event(_CIJFERS[teken], 'RELEASE', x, y)
        yield 0.05


def midden():
    _, region, _ = viewport()
    return region.x + region.width // 2, region.y + region.height // 2


def toets(type_, shift=False, ctrl=False, alt=False, plek=None):
    x, y = plek or midden()
    _event('MOUSEMOVE', 'NOTHING', x, y)
    _event(type_, 'PRESS', x, y, shift, ctrl, alt)
    _event(type_, 'RELEASE', x, y, shift, ctrl, alt)


def muis(x, y):
    _event('MOUSEMOVE', 'NOTHING', x, y)


def klik(x, y, knop='LEFTMOUSE'):
    _event('MOUSEMOVE', 'NOTHING', x, y)
    _event(knop, 'PRESS', x, y)
    _event(knop, 'RELEASE', x, y)


def sleep(van, naar, knop='MIDDLEMOUSE', shift=False, stappen=12, ctrl=False):
    """Slepen in kleine stukjes en in een menselijk tempo: `yield from h.sleep(...)`.

    Alle gebeurtenissen tegelijk versturen werkt niet voor elke operator: pannen
    (Shift + middelste muisknop) bewoog dan niet (gemeten).
    """
    (x0, y0), (x1, y1) = van, naar
    _event('MOUSEMOVE', 'NOTHING', x0, y0, shift, ctrl)
    _event(knop, 'PRESS', x0, y0, shift, ctrl)
    yield 0.05
    for i in range(1, stappen + 1):
        f = i / stappen
        _event('MOUSEMOVE', 'NOTHING', x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, shift, ctrl)
        yield 0.02
    _event(knop, 'RELEASE', x1, y1, shift, ctrl)
    yield 0.05


def wiel(omhoog=True, keer=1):
    x, y = midden()
    _event('MOUSEMOVE', 'NOTHING', x, y)
    for _ in range(keer):
        _event('WHEELUPMOUSE' if omhoog else 'WHEELDOWNMOUSE', 'PRESS', x, y)


def scherm(punt):
    """3D-punt → venstercoördinaten."""
    from bpy_extras import view3d_utils
    _, region, space = viewport()
    p = view3d_utils.location_3d_to_region_2d(region, space.region_3d, punt)
    return (region.x + p.x, region.y + p.y) if p is not None else None


# --- verloop -------------------------------------------------------------------------------

def wacht_tot(voorwaarde, max_seconden=10.0, stap=0.1):
    """In een generator: `yield from wacht_tot(lambda: ..., 5)`. Geeft True/False terug."""
    begin = time.monotonic()
    while time.monotonic() - begin < max_seconden:
        if voorwaarde():
            return True
        yield stap
    return voorwaarde()


def rapporteer(fout=None):
    geslaagd = sum(c["ok"] for c in controles)
    data = {"samenvatting": {"geslaagd": geslaagd, "mislukt": len(controles) - geslaagd},
            "controles": controles, "fout": fout}
    (UITVOER / "rapport.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def draai(generator_functie, start_vertraging=2.0):
    """Start de test als timer-generator; sluit Blender af als de test klaar is."""
    gen = generator_functie()

    def stap():
        try:
            wacht = next(gen)
            return max(0.01, float(wacht or 0.05))
        except StopIteration:
            rapporteer()
        except Exception:
            traceback.print_exc()
            rapporteer(traceback.format_exc())
        bpy.ops.wm.quit_blender()
        return None

    # persistent: anders verdwijnt de test-timer zodra de motor een bestand laadt (Reset stap).
    bpy.app.timers.register(stap, first_interval=start_vertraging, persistent=True)


# --- gedeeld door de scenariotests ---------------------------------------------------------

def stap_id():
    m = motor()
    return m.stap["id"] if m.stap else None


def wacht_op_stap(sid, les=None, max_s=10):
    """`ok = yield from h.wacht_op_stap("selecteren", "h04-draaien")`"""
    m = motor()
    ok = yield from wacht_tot(lambda: m.modus == "stap" and stap_id() == sid
                              and (les is None or m.les["id"] == les), max_s)
    return ok


def op(naam, **kwargs):
    """Een knop van de leerpadbalk 'indrukken' (de operator, met het venster als context)."""
    window = venster()
    with bpy.context.temp_override(window=window, screen=window.screen):
        getattr(bpy.ops.leerpad, naam)(**kwargs)


def audit(naam):
    """De actieve sneltoetsen moeten precies de whitelist van de huidige stap zijn."""
    from leerpad.engine import sneltoetsen
    actief = sneltoetsen.actieve_items()
    toetsen = motor().interface.toetsen

    def past(item, t):
        kms = t["keymap"] if isinstance(t["keymap"], list) else [t["keymap"]]
        return (item["keymap"] in kms and item["operator"] == t["operator"]
                and ("toets" not in t or item["toets"] == t["toets"])
                and ("waarde" not in t or item["waarde"] == t["waarde"])
                and (t.get("elke_modifier")
                     or all(item[mod] == (1 if t.get(mod) else 0) for mod in ("shift", "ctrl", "alt"))))

    teveel = [a for a in actief if not any(past(a, t) for t in toetsen)]
    ontbreekt = [t for t in toetsen if not any(past(a, t) for a in actief)]
    return check(f"{naam}: sneltoetsen precies volgens whitelist ({len(actief)} actief)",
                 not teveel and not ontbreekt, f"teveel={teveel[:3]} ontbreekt={ontbreekt[:3]}")


def navigatie_bol(as_, positief=True, straal=0.8):
    """Venstercoördinaten van een as-bol van de Navigation gizmo (view3d_gizmo_navigate.cc)."""
    from mathutils import Vector
    _, region, space = viewport()
    prefs = bpy.context.preferences
    schaal = prefs.system.dpi / 72
    grootte = prefs.view.gizmo_size_navigate_v3d
    afstand = schaal * (10 + grootte / 2)
    cx, cy = region.x + region.width - afstand, region.y + region.height - afstand
    richting = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}[as_]
    v = space.region_3d.view_rotation.inverted() @ (richting if positief else -richting)
    r = grootte / 2 * schaal * straal
    return cx + v.x * r, cy + v.y * r


def g_typ(sneltoets, as_, getal):
    """Bijv. G, X, '2', Enter: met de muis in het midden en in typtempo."""
    muis(*midden())
    druk(sneltoets)
    yield 0.1
    if as_:
        druk(as_)
        yield 0.1
    yield from typ(getal)
    druk('RET')
    yield 0.3


def typ_tekst(tekst):
    """Tekst typen in een tekstveld of zoekmenu (letters met unicode, zoals een toetsenbord)."""
    for teken in tekst:
        x, y = _laatste
        toets = teken.upper() if teken.isalpha() else {" ": "SPACE", ".": "PERIOD", "-": "MINUS"}.get(teken, teken)
        if teken.isdigit():
            toets = _CIJFERS[teken]
        _event(toets, 'PRESS', x, y, unicode=teken)
        _event(toets, 'RELEASE', x, y)
        yield 0.04


def object_(naam):
    return bpy.data.objects.get(naam)


def klik_object(naam, shift=False):
    plek = scherm(bpy.data.objects[naam].matrix_world.translation)
    if shift:
        toets('LEFTMOUSE', shift=True, plek=plek)
    else:
        klik(*plek)
    yield 0.3


def menu_zoek(sneltoets, naam, shift=False, ctrl=False):
    """Een menu openen en het item kiezen door de naam te typen (zoekfunctie van het menu) en Enter."""
    muis(*midden())
    druk(sneltoets, shift=shift, ctrl=ctrl)
    yield 0.5
    yield from typ_tekst(naam.lower())
    yield 0.3
    druk('RET')
    yield 0.6


def editor(soort):
    """(area, WINDOW-regio) van een editor, bijv. 'OUTLINER' of 'PROPERTIES'."""
    for area in venster().screen.areas:
        if area.type == soort:
            return area, next(r for r in area.regions if r.type == 'WINDOW')
    return None, None


def outliner_rij(index):
    """Midden van de n-de regel in de Outliner (0 = Scene Collection)."""
    _, region = editor('OUTLINER')
    schaal = bpy.context.preferences.system.dpi / 72
    return region.x + 90 * schaal, region.y + region.height - (index + 0.5) * 20 * schaal


def outliner_oogje(index):
    _, region = editor('OUTLINER')
    schaal = bpy.context.preferences.system.dpi / 72
    return region.x + region.width - 38 * schaal, outliner_rij(index)[1]


def operator_in(soort, operator, *args, **kwargs):
    """Een operator aanroepen met een editor als context (als terugval voor een menu-klik)."""
    area, region = editor(soort) if soort != 'VIEW_3D' else viewport()[:2]
    window = venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        return operator(*args, **kwargs)


def venster_zichtbaar(naam="zichtbaarheid"):
    """Is het venster echt getekend? Een bedekt venster geeft zwarte (of verschoven) schermafdrukken,
    en dan werkt ook het aanwijzen van gizmo's niet (gemeten). Tests melden dat apart."""
    import numpy as np
    schermafdruk(naam)
    beeld = bpy.data.images.load(str(UITVOER / f"{naam}.png"), check_existing=False)
    data = np.empty(len(beeld.pixels), np.float32)
    beeld.pixels.foreach_get(data)
    bpy.data.images.remove(beeld)
    return float(data.std()) > 0.01


# --- Shader Editor ---------------------------------------------------------------------------

def shader_editor():
    """(area, WINDOW-regio) van de Shader Editor, of (None, None)."""
    from leerpad.engine import onthulling
    return onthulling.shader_editor(venster())


def node_plek(node, rij=None, rechts=False):
    """Venstercoördinaten van een node: zijn kopregel (rij None) of een socket-rij.

    Node-coördinaten keer de UI-schaal zijn view-coördinaten (gemeten in een probe). De eerste
    socket-rij ligt 33 eenheden onder de bovenrand, elke volgende 22 verder (Principled BSDF:
    BSDF 33, Base Color 55; Material Output: Surface 59, onder de keuzelijst All). Uitgangen
    zitten op de rechterrand, ingangen op de linkerrand.
    """
    _, region = shader_editor()
    schaal = bpy.context.preferences.system.dpi / 72
    links = node.location_absolute
    if rij is None:
        x, y = links.x + node.width / 2, links.y - 10
    else:
        x, y = links.x + (node.width if rechts else 0.0), links.y - rij
    rx, ry = region.view2d.view_to_region(x * schaal, y * schaal, clip=False)
    return region.x + rx, region.y + ry


def in_shader(fx=0.5, fy=0.5):
    """Een punt in de Shader Editor, als fractie van de breedte en hoogte."""
    _, region = shader_editor()
    return region.x + region.width * fx, region.y + region.height * fy


def shader_toets(type_, shift=False, ctrl=False, plek=None):
    toets(type_, shift=shift, ctrl=ctrl, plek=plek or in_shader())


def shader_wiel(omhoog=True, keer=1):
    x, y = in_shader()
    _event('MOUSEMOVE', 'NOTHING', x, y)
    for _ in range(keer):
        _event('WHEELUPMOUSE' if omhoog else 'WHEELDOWNMOUSE', 'PRESS', x, y)


def shader_toevoegen(naam, plek=None):
    """Shift+A in de Shader Editor, het item zoeken door te typen, Enter, en neerzetten met een klik."""
    x, y = plek or in_shader(0.15, 0.5)
    muis(x, y)
    druk('A', shift=True)
    yield 0.5
    yield from typ_tekst(naam.lower())
    yield 0.3
    druk('RET')
    yield 0.4
    _event('MOUSEMOVE', 'NOTHING', x + 5, y)
    yield 0.1
    _event('LEFTMOUSE', 'PRESS', x + 5, y)
    _event('LEFTMOUSE', 'RELEASE', x + 5, y)
    yield 0.4


# --- Timeline ---------------------------------------------------------------------------------

def naar_frame(frame):
    """Met de pijltjes naar een frame, met de muis in de viewport."""
    muis(*midden())
    huidig = bpy.context.scene.frame_current
    for _ in range(abs(frame - huidig)):
        druk('RIGHT_ARROW' if frame > huidig else 'LEFT_ARROW')
        yield 0.02
    yield 0.2


def keyframe(frame=None):
    """Naar een frame en dan I, met de muis in de viewport."""
    if frame is not None:
        yield from naar_frame(frame)
    muis(*midden())
    druk('I')
    yield 0.3


def menu_of(openen, zoekterm, gelukt, terugval):
    """Een menu openen, `zoekterm` typen en Enter; lukt dat niet, dan de terugval. Geeft 'menu' of 'terugval'."""
    openen()
    yield 0.5
    yield from typ_tekst(zoekterm)
    yield 0.3
    druk('RET')
    yield 0.6
    if gelukt():
        return "menu"
    druk('ESC')
    yield 0.2
    terugval()
    yield 0.4
    return "terugval"


def modifier_toevoegen(soort, zoekterm):
    """Add Modifier en zoeken: `hoe = yield from h.modifier_toevoegen('BEVEL', "bevel")`."""
    def openen():
        muis(*midden())
        operator_in('PROPERTIES', bpy.ops.wm.call_menu, 'INVOKE_DEFAULT', name="OBJECT_MT_modifier_add")
    return (yield from menu_of(openen, zoekterm,
                               lambda: any(m.type == soort for m in bpy.context.view_layer.objects.active.modifiers),
                               lambda: operator_in('PROPERTIES', bpy.ops.object.modifier_add, type=soort)))


def outliner_klik(naam):
    """Een object aanklikken in de Outliner (bovenste niveau, op naam gesorteerd)."""
    namen = sorted((o.name for o in venster().scene.objects if o.parent is None), key=str.lower)
    klik(*outliner_rij(1 + namen.index(naam)))
    yield 0.4


def tab(soort):
    """De Properties-editor op een tab zetten (direct; de tabs zelf zijn getest in H11 en H22)."""
    area, _ = editor('PROPERTIES')
    area.spaces.active.context = soort
    yield 0.5


def afspelen(tot, max_s=60):
    """Spatie in de viewport, wachten tot dit frame, en weer stoppen. `ok = yield from h.afspelen(40)`."""
    toets('SPACE')
    ok = yield from wacht_tot(lambda: bpy.context.scene.frame_current >= tot, max_s)
    return ok


def stop_en_terug():
    toets('SPACE')
    yield 0.4
    toets('LEFT_ARROW', shift=True)
    yield 0.6
