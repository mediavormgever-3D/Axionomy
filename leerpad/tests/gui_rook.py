# SPDX-License-Identifier: GPL-3.0-or-later
"""Rooktest: start de motor, kijk of hij in H01 terechtkomt, en maak schermafdrukken."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gui_hulp as h  # noqa: E402


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus not in ("laden",), 10)
    h.check("Motor gestart", ok, m.modus)
    h.check("Geen fouten in de lessen", not m.fouten, m.fouten[:3])
    h.check("Begint met de demo van H01", m.modus == "demo" and m.les["id"] == "h01-ruimte", m.modus)
    yield 3.0
    h.schermafdruk("01_demo")
    ok = yield from h.wacht_tot(lambda: m.modus == "stap", 20)
    h.check("Na de demo: stap 1", ok and m.stap_i == 0, f"{m.modus} {m.stap_i}")
    yield 2.5
    h.schermafdruk("02_welkom")
    from leerpad.engine import sneltoetsen
    actief = sneltoetsen.actieve_items()
    h.check("Welkom: geen sneltoetsen actief", not actief, actief[:5])


h.draai(test)
