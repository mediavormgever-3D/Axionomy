# SPDX-License-Identifier: GPL-3.0-or-later
"""Toestand van de PoC en wat elke stap ontgrendelt. Ontgrendelingen stapelen op."""

STAPPEN = [
    {
        "titel": "Stap 0 · alleen kijken",
        "toetsen": set(),
        "overlay": {},
    },
    {
        "titel": "Stap 1 · de X-as en rondkijken (middelste muisknop)",
        "toetsen": {("3D View", "view3d.rotate")},
        "overlay": {"show_axis_x": True},
    },
]

toestand = {"stap": 0, "klaar": False}


def ontgrendeld():
    """Alle sneltoetsen en overlay-instellingen tot en met de huidige stap."""
    toetsen, overlay = set(), {}
    for stap in STAPPEN[: toestand["stap"] + 1]:
        toetsen |= stap["toetsen"]
        overlay.update(stap["overlay"])
    return toetsen, overlay
