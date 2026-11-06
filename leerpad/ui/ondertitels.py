# SPDX-License-Identifier: GPL-3.0-or-later
"""Ondertitels en uitlegkaart onderin de viewport (§2.8).

Eén kaart: bovenaan het hoofdstuk en de stap, daaronder de zinnen van de stap. De zin die
nu wordt uitgesproken is wit, eerdere zinnen lichtgrijs; zinnen die nog moeten komen zijn
nog niet te zien. Zo is de kaart ondertitel én geheugensteun tegelijk. Wat de student moet
doen (de hoe-zinnen) is geel, zodat de handeling opvalt tussen de uitleg.
"""

import blf
import bpy
import gpu
from gpu_extras.batch import batch_for_shader

from ..engine.taal import T

_handle = None

WIT = (1.0, 1.0, 1.0, 1.0)
GRIJS = (0.78, 0.80, 0.84, 1.0)
KOP = (0.95, 0.60, 0.20, 1.0)
HINT = (0.55, 0.80, 1.0, 1.0)
MELDING = (1.0, 0.82, 0.30, 1.0)
GOED = (0.45, 0.90, 0.50, 1.0)
OPDRACHT = (1.0, 0.86, 0.42, 1.0)        # hoe-zin die nu wordt uitgesproken
OPDRACHT_EERDER = (0.88, 0.78, 0.52, 1.0)  # hoe-zin van eerder in de stap
VLAK = (0.08, 0.09, 0.11, 0.82)


def _schaal():
    system = bpy.context.preferences.system
    return getattr(system, "dpi", 72) / 72.0


def _regels(tekst, grootte, breedte):
    blf.size(0, grootte)
    regels, regel = [], ""
    for woord in tekst.split():
        proef = f"{regel} {woord}".strip()
        if regel and blf.dimensions(0, proef)[0] > breedte:
            regels.append(regel)
            regel = woord
        else:
            regel = proef
    if regel:
        regels.append(regel)
    return regels


def _teken():
    from ..engine.motor import M
    w = M.weergave()
    if w["verberg"]:
        return
    region = bpy.context.region
    s = _schaal()
    groot, klein = round(19 * s), round(13 * s)
    marge, rand = round(28 * s), round(14 * s)
    breedte = min(region.width - 2 * marge, round(860 * s))
    tekstbreedte = breedte - 2 * rand

    regels = []  # (tekst, grootte, kleur)
    if w["goed"]:
        regels.append((T("Goed zo!"), groot, GOED))
    if w["melding"]:
        regels += [(r, klein, MELDING) for r in _regels(w["melding"], klein, tekstbreedte)]
    for i, zin in enumerate(w["zinnen"]):
        if zin in w.get("opdracht", ()):
            kleur = OPDRACHT if i == w["huidig"] else OPDRACHT_EERDER
        else:
            kleur = WIT if i == w["huidig"] else GRIJS
        regels += [(r, groot, kleur) for r in _regels(zin, groot, tekstbreedte)]
    for zin in w["hint"]:
        regels += [(r, groot, HINT) for r in _regels(T("Hint: ") + zin, groot, tekstbreedte)]
    c = w.get("creatief")
    if c:
        if c["status"]:
            regels += [(r, groot, HINT) for r in _regels(c["status"], groot, tekstbreedte)]
        if c["melding"]:
            regels += [(r, klein, MELDING) for r in _regels(c["melding"], klein, tekstbreedte)]
        kleur = GOED if c["soort"] == "af" else HINT
        voor = T("Tip: ") if c["soort"] in ("tip", "blik") else ""
        for zin in c["tip"]:
            regels += [(r, groot, kleur) for r in _regels(voor + zin, groot, tekstbreedte)]
        if c["model"]:
            regels += [(r, klein, GRIJS) for r in _regels(T("De computer kan het mis hebben. Jij beslist."), klein, tekstbreedte)]
    if not regels and not w["kop"]:
        return

    regelhoogte = {groot: round(groot * 1.45), klein: round(klein * 1.6)}
    hoogte = 2 * rand + round(klein * 1.8) + sum(regelhoogte[g] for _, g, _ in regels)
    x = (region.width - breedte) // 2
    y = marge

    shader = gpu.shader.from_builtin('UNIFORM_COLOR')
    batch = batch_for_shader(shader, 'TRIS', {"pos": [(x, y), (x + breedte, y), (x + breedte, y + hoogte), (x, y + hoogte)]},
                             indices=((0, 1, 2), (0, 2, 3)))
    gpu.state.blend_set('ALPHA')
    shader.uniform_float("color", VLAK)
    batch.draw(shader)
    gpu.state.blend_set('NONE')

    cy = y + hoogte - rand - klein
    blf.size(0, klein)
    blf.color(0, *KOP)
    blf.position(0, x + rand, cy, 0)
    blf.draw(0, w["kop"])
    cy -= round(klein * 0.8)
    for tekst, grootte, kleur in regels:
        cy -= regelhoogte[grootte]
        blf.size(0, grootte)
        blf.color(0, *kleur)
        blf.position(0, x + rand, cy + round(grootte * 0.3), 0)
        blf.draw(0, tekst)


def register():
    global _handle
    _handle = bpy.types.SpaceView3D.draw_handler_add(_teken, (), 'WINDOW', 'POST_PIXEL')


def unregister():
    global _handle
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        _handle = None
