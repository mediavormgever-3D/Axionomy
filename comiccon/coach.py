# SPDX-License-Identifier: GPL-3.0-or-later
"""De begeleiding in beeld: een kaart onderin de viewport, en het welkomstscherm in de lobby.

Getekend met gpu en blf, zoals de ondertitels van de lesmotor (leerpad/ui/ondertitels.py).
Koppen in Titan One, de rest in Blenders eigen letter.
"""

import time

import blf
import bpy
import gpu
from gpu_extras.batch import batch_for_shader

from . import paden

_handle = None
_kop_font = None

WIT = (1.0, 1.0, 1.0, 1.0)
GRIJS = (0.72, 0.74, 0.80, 1.0)
ORANJE = (1.0, 0.62, 0.15, 1.0)
GEEL = (1.0, 0.84, 0.12, 1.0)
BLAUW = (0.55, 0.78, 1.0, 1.0)
GROEN = (0.45, 0.92, 0.50, 1.0)
VLAK = (0.06, 0.06, 0.09, 0.86)
PUNT_UIT = (0.35, 0.36, 0.42, 1.0)

_vorige = None


def _kern():
    from . import kern
    return kern


def ververs():
    for w in bpy.context.window_manager.windows:
        for area in w.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


def tik():
    """Alleen opnieuw tekenen als er iets veranderd is (of als 'Goed zo!' net verloopt)."""
    global _vorige
    k = _kern()
    v = k.T.v()
    nu = (k.T.naam, k.T.actief, v.stap if v else None, v.goed_tot > time.monotonic() if v else None,
          k.T.melding, _render_tekst())
    if nu != _vorige:
        _vorige = nu
        ververs()


def _render_tekst():
    from . import render
    return render.status()


def _schaal():
    return getattr(bpy.context.preferences.system, "dpi", 72) / 72.0


def _regels(font, tekst, grootte, breedte):
    blf.size(font, grootte)
    regels, regel = [], ""
    for woord in tekst.split():
        proef = f"{regel} {woord}".strip()
        if regel and blf.dimensions(font, proef)[0] > breedte:
            regels.append(regel)
            regel = woord
        else:
            regel = proef
    if regel:
        regels.append(regel)
    return regels


def _rechthoek(x, y, b, h, kleur):
    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    batch = batch_for_shader(shader, 'TRIS', {"pos": [(x, y), (x + b, y), (x + b, y + h), (x, y + h)]},
                             indices=((0, 1, 2), (0, 2, 3)))
    gpu.state.blend_set('ALPHA')
    shader.uniform_float("color", kleur)
    batch.draw(shader)
    gpu.state.blend_set('NONE')


def _tekst(font, tekst, x, y, grootte, kleur):
    blf.size(font, grootte)
    blf.color(font, *kleur)
    blf.position(font, x, y, 0)
    blf.draw(font, tekst)


def _kopfont():
    global _kop_font
    if _kop_font is None or _kop_font < 0:
        _kop_font = blf.load(str(paden.FONTS / "TitanOne-Regular.ttf"))
    return _kop_font if _kop_font >= 0 else 0


def _teken():
    if bpy.context.window.screen.is_temporary:
        return
    k = _kern()
    region = bpy.context.region
    s = _schaal()
    if k.T.actief is None:
        _welkom(region, s, k)
        return
    _kaart(region, s, k)


def _welkom(region, s, k):
    kf = _kopfont()
    groot = round(58 * s)
    regels = ["Zet jouw naam", "in 3D!"]
    y = region.height * 0.84
    for i, regel in enumerate(regels):
        blf.size(kf, groot)
        b = blf.dimensions(kf, regel)[0]
        _tekst(kf, regel, (region.width - b) / 2 + 4 * s, y - i * groot * 1.15 - 4 * s, groot, (0.75, 0.25, 0.05, 1))
        _tekst(kf, regel, (region.width - b) / 2, y - i * groot * 1.15, groot, GEEL if i == 0 else WIT)
    sub = round(18 * s)
    aantal = {2: "Twee", 3: "Drie", 4: "Vier", 5: "Vijf", 6: "Zes"}.get(len(k.SCENES), str(len(k.SCENES)))
    onder = [f"{aantal} korte opdrachten in Blender, het programma waarmee films en games gemaakt worden.",
             "Klik rechtsboven op  Start: typ je naam."]
    if k.T.melding:
        onder = [k.T.melding]
    for i, regel in enumerate(onder):
        blf.size(0, sub)
        b = blf.dimensions(0, regel)[0]
        _tekst(0, regel, (region.width - b) / 2, y - 2 * groot * 1.15 - i * sub * 1.7, sub, GRIJS if i == 0 else ORANJE)
    klein = round(13 * s)
    regel = "Mediavormgeving · 3D & Game Art · Art & Animation Design"
    blf.size(0, klein)
    _tekst(0, regel, (region.width - blf.dimensions(0, regel)[0]) / 2, 30 * s, klein, GRIJS)


def _kaart(region, s, k):
    d, v = k.T.scene_def(), k.T.v()
    groot, klein, kop = round(19 * s), round(13 * s), round(12 * s)
    marge, rand = round(22 * s), round(16 * s)
    breedte = min(region.width - 2 * marge, round(900 * s))
    tekstbreedte = breedte - 2 * rand
    kf = _kopfont()

    regels = []   # (font, tekst, grootte, kleur)
    goed = v is not None and v.goed_tot > time.monotonic()
    status = _render_tekst()
    if status:
        regels += [(0, r, groot, GEEL) for r in _regels(0, status, groot, tekstbreedte)]
    elif k.T.melding:
        regels += [(0, r, groot, GEEL) for r in _regels(0, k.T.melding, groot, tekstbreedte)]
    elif goed:
        regels.append((kf, "Goed zo!", round(26 * s), GROEN))
    elif v.stap < len(d.STAPPEN):
        stap = d.STAPPEN[v.stap]
        regels += [(0, r, groot, WIT) for r in _regels(0, stap.tekst, groot, tekstbreedte)]
        if stap.blender:
            tekst = "In echte Blender: " + stap.blender
            regels += [(0, r, klein, BLAUW) for r in _regels(0, tekst, klein, tekstbreedte)]
    else:
        regels += [(0, r, groot, GROEN) for r in _regels(0, d.KLAAR, groot, tekstbreedte)]

    hoogtes = [round(g * 1.45) for _, _, g, _ in regels]
    hoogte = 2 * rand + round(kop * 2.0) + sum(hoogtes)
    x = (region.width - breedte) // 2
    y = marge
    _rechthoek(x, y, breedte, hoogte, VLAK)
    _rechthoek(x, y + hoogte - round(3 * s), breedte, round(3 * s), ORANJE)

    cy = y + hoogte - rand - kop
    totaal = len(d.STAPPEN)
    nr = min(v.stap + 1, totaal)
    kopregel = f"SCÈNE {d.NUMMER} VAN {len(k.SCENES)} · {d.TITEL.upper()} · STAP {nr} VAN {totaal}"
    _tekst(0, kopregel, x + rand, cy, kop, ORANJE)
    blf.size(0, kop)
    px = x + rand + blf.dimensions(0, kopregel)[0] + round(14 * s)
    for i in range(totaal):
        kleur = GROEN if i < v.stap else (ORANJE if i == v.stap else PUNT_UIT)
        _rechthoek(px + i * round(13 * s), cy, round(8 * s), round(8 * s), kleur)
    cy -= round(kop * 0.8)
    for (font, tekst, grootte, kleur), h in zip(regels, hoogtes):
        cy -= h
        _tekst(font, tekst, x + rand, cy + round(grootte * 0.3), grootte, kleur)


def register():
    global _handle
    _handle = bpy.types.SpaceView3D.draw_handler_add(_teken, (), 'WINDOW', 'POST_PIXEL')


def unregister():
    global _handle
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        _handle = None
