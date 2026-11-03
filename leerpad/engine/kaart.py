# SPDX-License-Identifier: GPL-3.0-or-later
"""De voortgangskaart: één PNG om in Canvas in te leveren (§2.7, D-19).

Op de kaart: naam, hoofdstuk, datum, een beeld van de eindopdracht zoals de student die
maakte, een strook met alle hoofdstukken (voltooide in kleur), tijd en hints.
Tekst en vlakken tekenen we met de GPU in een offscreen-buffer; het eindbeeld (een
schermafdruk van de viewport) plakken we er daarna met numpy in.
"""

import re
from datetime import date

import blf
import bpy
import gpu
import numpy as np
from gpu_extras.batch import batch_for_shader
from mathutils import Matrix

from .. import NAAM, platform
from .taal import T

BREED, HOOG = 1600, 900
BEELD = (60, 150, 960, 540)  # x, y, breedte, hoogte van het eindbeeld

ACHTERGROND = (0.11, 0.12, 0.14, 1.0)
VLAK = (0.17, 0.18, 0.21, 1.0)
WIT = (0.95, 0.95, 0.95, 1.0)
GRIJS = (0.62, 0.64, 0.68, 1.0)
ACCENT = (0.95, 0.55, 0.15, 1.0)    # oranje, zoals Blender
GROEN = (0.35, 0.75, 0.40, 1.0)


def eindbeeld_pad(les_id):
    map_ = platform.gebruikersmap() / "kaarten"
    map_.mkdir(parents=True, exist_ok=True)
    return map_ / f"{les_id}-eindbeeld.png"


def maak_eindbeeld(window, area, les_id):
    """Schermafdruk van de viewport. De operator tekent eerst opnieuw (zonder popups)."""
    with bpy.context.temp_override(window=window, screen=window.screen, area=area):
        bpy.ops.screen.screenshot_area(filepath=str(eindbeeld_pad(les_id)), check_existing=False)


def _rechthoek(shader, x, y, w, h, kleur):
    batch = batch_for_shader(shader, 'TRIS', {"pos": [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]},
                             indices=((0, 1, 2), (0, 2, 3)))
    shader.uniform_float("color", kleur)
    batch.draw(shader)


def _tekst(x, y, tekst, grootte, kleur):
    blf.size(0, grootte)
    blf.color(0, *kleur)
    blf.position(0, x, y, 0)
    blf.draw(0, tekst)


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


def _minuten(seconden):
    minuten = round(seconden / 60)
    return T("minder dan een minuut") if minuten < 1 else f"{minuten} min"


def _teken(gegevens):
    """Alles behalve het eindbeeld, in een offscreen-buffer; geeft een numpy-array (H, B, 4)."""
    offscreen = gpu.types.GPUOffScreen(BREED, HOOG)
    with offscreen.bind():
        fb = gpu.state.active_framebuffer_get()
        fb.clear(color=ACHTERGROND)
        with gpu.matrix.push_pop(), gpu.matrix.push_pop_projection():
            gpu.matrix.load_matrix(Matrix.Identity(4))
            gpu.matrix.load_projection_matrix(Matrix((
                (2.0 / BREED, 0.0, 0.0, -1.0),
                (0.0, 2.0 / HOOG, 0.0, -1.0),
                (0.0, 0.0, 1.0, 0.0),
                (0.0, 0.0, 0.0, 1.0))))
            shader = gpu.shader.from_builtin('UNIFORM_COLOR')
            gpu.state.blend_set('ALPHA')

            _rechthoek(shader, 0, HOOG - 8, BREED, 8, ACCENT)
            _tekst(60, HOOG - 70, T("{} · voortgangskaart").format(NAAM), 22, ACCENT)
            _tekst(BREED - 260, HOOG - 70, gegevens["datum"], 22, GRIJS)
            _tekst(60, HOOG - 130, gegevens["naam"], 44, WIT)
            _tekst(60, HOOG - 185, gegevens["hoofdstuk"], 28, WIT)
            _tekst(60 + blf.dimensions(0, gegevens["hoofdstuk"])[0] + 24, HOOG - 185,
                   gegevens["status"], 28, GROEN if gegevens["klaar"] else ACCENT)

            x, y, w, h = BEELD
            _rechthoek(shader, x - 4, y - 4, w + 8, h + 8, VLAK)
            if not gegevens["eindbeeld"]:
                _tekst(x + 40, y + h / 2, T("Nog geen eindopdracht gemaakt"), 24, GRIJS)

            kx, ky = 1060, HOOG - 250
            _tekst(kx, ky, T("Leerdoel"), 20, GRIJS)
            for i, regel in enumerate(_regels(gegevens["leerdoel"], 22, BREED - kx - 60)):
                _tekst(kx, ky - 34 - 30 * i, regel, 22, WIT)
            ky -= 34 + 30 * len(_regels(gegevens["leerdoel"], 22, BREED - kx - 60)) + 30
            for label, waarde in gegevens["cijfers"]:
                _tekst(kx, ky, label, 20, GRIJS)
                _tekst(kx + 180, ky, waarde, 22, WIT)
                ky -= 38

            # Strook met alle hoofdstukken onderaan.
            strook = gegevens["strook"]
            if strook:
                breedte = min(60, (BREED - 120) / len(strook))
                for i, (nummer, status) in enumerate(strook):
                    bx = 60 + i * breedte
                    kleur = GROEN if status == "klaar" else (ACCENT if status == "nu" else VLAK)
                    _rechthoek(shader, bx, 50, breedte - 6, 46, kleur)
                    _tekst(bx + 6, 66, f"{nummer:02d}", 16, WIT if status != "open" else GRIJS)
            gpu.state.blend_set('NONE')
        buffer = fb.read_color(0, 0, BREED, HOOG, 4, 0, 'FLOAT')
    offscreen.free()
    try:
        pixels = np.frombuffer(buffer, dtype=np.float32).copy()
    except (TypeError, ValueError):
        pixels = np.array(buffer.to_list(), dtype=np.float32)
    return pixels.reshape(HOOG, BREED, 4)


def _plak_eindbeeld(pixels, pad):
    x, y, w, h = BEELD
    beeld = bpy.data.images.load(str(pad), check_existing=False)
    try:
        bw, bh = beeld.size
        factor = min(w / bw, h / bh)
        nw, nh = max(1, int(bw * factor)), max(1, int(bh * factor))
        beeld.scale(nw, nh)
        data = np.empty(nw * nh * 4, dtype=np.float32)
        beeld.pixels.foreach_get(data)
        x0, y0 = x + (w - nw) // 2, y + (h - nh) // 2
        pixels[y0:y0 + nh, x0:x0 + nw] = data.reshape(nh, nw, 4)
    finally:
        bpy.data.images.remove(beeld)


def _bestandsnaam(tekst):
    return re.sub(r'[<>:"/\\|?*]+', "", tekst).strip() or "student"


def maak(voortgang_data, lessen, les):
    """Maak de kaart voor `les` en geef het pad terug."""
    h = voortgang_data["hoofdstukken"].get(les["id"], {})
    klaar = h.get("status") == "klaar"
    nummer = les["nummer"]
    eindbeeld = eindbeeld_pad(les["id"])
    strook = []
    for andere in lessen:
        status = voortgang_data["hoofdstukken"].get(andere["id"], {}).get("status")
        strook.append((andere["nummer"], "klaar" if status == "klaar" else ("nu" if andere is les else "open")))
    stappen = len(les["stappen"])
    gegevens = {
        "naam": voortgang_data.get("naam") or T("(naam onbekend)"),
        "datum": date.today().strftime("%d-%m-%Y"),
        "hoofdstuk": f"H{nummer:02d} {les['titel']}",
        "status": T("voltooid") if klaar else T("bezig: {} van {} stappen").format(len(h.get("voltooide_stappen", [])), stappen),
        "klaar": klaar,
        "leerdoel": les.get("leerdoel", ""),
        "eindbeeld": eindbeeld.exists(),
        "cijfers": [(T("Tijd"), _minuten(h.get("seconden", 0))),
                    (T("Stappen"), T("{} van {}").format(len(h.get("voltooide_stappen", [])), stappen)),
                    (T("Hints"), str(h.get("hints", 0))),
                    (T("Resets"), str(h.get("resets", 0)))],
        "strook": strook,
    }
    pixels = _teken(gegevens)
    if eindbeeld.exists():
        _plak_eindbeeld(pixels, eindbeeld)
    pixels[..., 3] = 1.0

    map_ = platform.afbeeldingenmap()
    map_.mkdir(parents=True, exist_ok=True)
    pad = map_ / f"{_bestandsnaam(voortgang_data.get('naam', ''))} - H{nummer:02d} {les['titel']} - {date.today():%Y-%m-%d}.png"
    beeld = bpy.data.images.new(f"{NAAM}-kaart", BREED, HOOG, alpha=False)
    try:
        beeld.pixels.foreach_set(pixels.ravel())
        beeld.filepath_raw = str(pad)
        beeld.file_format = 'PNG'
        beeld.save()
    finally:
        bpy.data.images.remove(beeld)
    return pad
