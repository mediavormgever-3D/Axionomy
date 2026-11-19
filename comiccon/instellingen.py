# SPDX-License-Identifier: GPL-3.0-or-later
"""Alles wat je op de stand nog wilt bijstellen, op één plek.

Rendertijd hangt vooral af van de laptop. Duurt een video te lang, zet dan RENDER_PROCENT op 50
of SAMPLES lager. Tests kunnen beide overschrijven met omgevingsvariabelen.
"""

import os

# Beeld van de render (en van de camera in de viewport).
RESOLUTIE = (1280, 720)
RENDER_PROCENT = int(os.environ.get("COMICCON_RENDER_PROCENT", "100"))
SAMPLES = int(os.environ.get("COMICCON_SAMPLES", "24"))       # Eevee, per beeld in de render
VIEWPORT_SAMPLES = 8                                           # Eevee in de viewport: snel genoeg om mee te spelen
FPS = 24

# Scène Vuur: Resolution Divisions van het Mantaflow-domein. Hoger = scherper vuur, maar trager:
# 80 kost op een i9-13980HX ± 0,4 s per frame (gemeten). Op een snelle workstation mag 96 of 112.
VUUR_RESOLUTIE = int(os.environ.get("COMICCON_VUUR_RES", "80"))

# Langer past niet mooi in beeld en maakt de physics traag (meer vertices).
MAX_NAAM = 14

# Grootte van de interface. 1.0 is Blenders standaard; op een groot scherm op de stand mag het groter.
UI_SCHAAL = float(os.environ.get("COMICCON_UI_SCHAAL", "1.1"))

# Volledig scherm bij het starten (Windows-taakbalk weg). Uitzetten via het menu rechtsboven.
VOLLEDIG_SCHERM = os.environ.get("COMICCON_GEEN_VOLLEDIG_SCHERM") is None

# Alleen voor tests: render van het filmpje stopt na zoveel frames (0 = alles).
FILM_FRAMES = int(os.environ.get("COMICCON_FILM_FRAMES", "0"))
