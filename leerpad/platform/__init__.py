# SPDX-License-Identifier: GPL-3.0-or-later
"""Alles wat per besturingssysteem verschilt (D-14). Nu alleen Windows; macOS volgt later."""

from .windows import afbeeldingenmap, gebruikersmap, open_map, stop_mee_met_blender, vrij_geheugen_gb  # noqa: F401


def texturemap():
    """Afbeeldingen/Blenama4D/Textures: textures uit de lessen, en eigen foto's van de student."""
    return afbeeldingenmap() / "Textures"
