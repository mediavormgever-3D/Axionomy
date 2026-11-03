# SPDX-License-Identifier: GPL-3.0-or-later
"""Maak de textures voor H32 (Image Texture): hout.png en tegels.png, ook als wood.png en tiles.png.

Zelf gegenereerd (ruis en patronen), dus geen download en geen licentievraag. Draai met de
Python van Blender (die heeft numpy):

    app\\blender\\5.2\\python\\bin\\python.exe -I tools\\textures\\maak_textures.py
"""

import struct
import zlib
from pathlib import Path

import numpy as np

MAAT = 512
DOEL = Path(__file__).resolve().parents[2] / "lessen" / "h32-image-texture" / "textures"
DOEL_NORMAAL = Path(__file__).resolve().parents[2] / "lessen" / "h52-shader-verdiept" / "textures"


def schrijf_png(pad, rgb):
    """RGB (hoogte × breedte × 3, 0–1) als 8-bit PNG, zonder extra bibliotheken."""
    data = (np.clip(rgb, 0.0, 1.0) * 255 + 0.5).astype(np.uint8)
    hoogte, breedte, _ = data.shape
    rauw = b"".join(b"\x00" + data[y].tobytes() for y in range(hoogte))

    def blok(soort, inhoud):
        return (struct.pack(">I", len(inhoud)) + soort + inhoud
                + struct.pack(">I", zlib.crc32(soort + inhoud) & 0xFFFFFFFF))

    pad.write_bytes(b"\x89PNG\r\n\x1a\n"
                    + blok(b"IHDR", struct.pack(">IIBBBBB", breedte, hoogte, 8, 2, 0, 0, 0))
                    + blok(b"IDAT", zlib.compress(rauw, 9))
                    + blok(b"IEND", b""))


def ruis(rng, cellen, maat=MAAT):
    """Gladde waardenruis (0–1), naadloos herhalend: bilineair tussen willekeurige roosterpunten."""
    rooster = rng.random((cellen, cellen))
    co = np.arange(maat) * cellen / maat
    i0 = np.floor(co).astype(int)
    f = co - i0
    f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cellen
    boven = rooster[i0][:, i0] * (1 - f)[None, :] + rooster[i0][:, i1] * f[None, :]
    onder = rooster[i1][:, i0] * (1 - f)[None, :] + rooster[i1][:, i1] * f[None, :]
    return boven * (1 - f)[:, None] + onder * f[:, None]


def octaven(rng, cellen, aantal=4):
    totaal, gewicht, som = np.zeros((MAAT, MAAT)), 1.0, 0.0
    for i in range(aantal):
        totaal += ruis(rng, cellen * 2 ** i) * gewicht
        som += gewicht
        gewicht *= 0.5
    return totaal / som


def hout(rng):
    """Vier verticale planken met jaarringen en donkere naden."""
    y, x = np.mgrid[0:MAAT, 0:MAAT] / MAAT
    licht, donker = np.array([0.78, 0.56, 0.34]), np.array([0.46, 0.29, 0.15])
    plank = np.floor(x * 4)
    verschuiving = (plank * 0.37) % 1.0
    vervorming = octaven(rng, 4) * 0.35
    nerf = 0.5 + 0.5 * np.sin((x * 4 % 1.0) * 18 + (y + verschuiving) * 3 + vervorming * 25)
    nerf = nerf ** 3
    mix = np.clip(nerf * 0.8 + octaven(rng, 16) * 0.3, 0, 1)
    kleur = licht[None, None, :] * (1 - mix[..., None]) + donker[None, None, :] * mix[..., None]
    kleur *= (0.9 + 0.2 * ((plank * 0.61) % 1.0))[..., None]   # elke plank iets anders van tint
    naad = np.minimum(x * 4 % 1.0, 1 - x * 4 % 1.0) < 0.012
    kleur[naad] *= 0.35
    return kleur


def tegels(rng):
    """Vier bij vier tegels (terracotta) met lichte voegen."""
    y, x = np.mgrid[0:MAAT, 0:MAAT] / MAAT
    tegel = np.array([0.72, 0.36, 0.22])
    voeg = np.array([0.82, 0.80, 0.74])
    kolom, rij = np.floor(x * 4), np.floor(y * 4)
    tint = ((kolom * 0.73 + rij * 0.41) % 1.0) * 0.18 + 0.91
    vlekken = octaven(rng, 8) * 0.25 + 0.875
    kleur = tegel[None, None, :] * (tint * vlekken)[..., None]
    rand = np.minimum(np.minimum(x * 4 % 1.0, 1 - x * 4 % 1.0), np.minimum(y * 4 % 1.0, 1 - y * 4 % 1.0))
    kleur[rand < 0.025] = voeg
    return kleur


def tegels_normaal(rng):
    """Normal map bij de tegels: de voegen liggen dieper, de tegels zijn een beetje oneffen."""
    y, x = np.mgrid[0:MAAT, 0:MAAT] / MAAT
    rand = np.minimum(np.minimum(x * 4 % 1.0, 1 - x * 4 % 1.0), np.minimum(y * 4 % 1.0, 1 - y * 4 % 1.0))
    hoogte = np.clip((rand - 0.02) / 0.03, 0.0, 1.0) + octaven(rng, 16) * 0.06
    dx = (np.roll(hoogte, -1, axis=1) - np.roll(hoogte, 1, axis=1)) * 6.0
    dy = (np.roll(hoogte, -1, axis=0) - np.roll(hoogte, 1, axis=0)) * 6.0
    # De PNG staat bovenaan beginnend en Blender leest V omhoog: daarom wisselt het teken van dy.
    richting = np.dstack((-dx, dy, np.ones_like(hoogte)))
    richting /= np.linalg.norm(richting, axis=2, keepdims=True)
    return richting * 0.5 + 0.5


def main():
    DOEL.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(29)
    beeld_hout, beeld_tegels = hout(rng), tegels(rng)
    # Onder beide namen: de Engelse lessen noemen wood.png en tiles.png (D-63).
    schrijf_png(DOEL / "hout.png", beeld_hout)
    schrijf_png(DOEL / "wood.png", beeld_hout)
    schrijf_png(DOEL / "tegels.png", beeld_tegels)
    schrijf_png(DOEL / "tiles.png", beeld_tegels)
    DOEL_NORMAAL.mkdir(parents=True, exist_ok=True)
    beeld_normaal = tegels_normaal(rng)
    schrijf_png(DOEL_NORMAAL / "tegels-normal.png", beeld_normaal)
    schrijf_png(DOEL_NORMAAL / "tiles-normal.png", beeld_normaal)
    for pad in sorted([*DOEL.glob("*.png"), *DOEL_NORMAAL.glob("*.png")]):
        print(f"{pad.name}: {pad.stat().st_size // 1024} kB")


if __name__ == "__main__":
    main()
