# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario zoals een bezoeker het doet: naam typen met het toetsenbord, Enter, en daarna de spatiebalk.

Ook: wat er gebeurt met tekens die de fonts niet kennen, en met een lege naam.
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def scenario():
    from comiccon import kern
    yield lambda: kern.T.gestart
    yield 2.0
    w = kern.venster()
    h.muis(w.width // 2, w.height // 2)
    yield 0.3
    h.typ("Daniël ☺")
    yield 0.5
    h.schermafdruk("n_01_getypt")
    h.toets('RET')
    yield 1.0
    if not kern.T.naam:
        print("Na één keer Enter nog geen naam; nog een keer Enter", flush=True)
        h.toets('RET')
        yield 1.5
    yield lambda: kern.T.actief == 0
    yield 2.0
    h.controleer(kern.T.naam == "Daniël", "naam via het toetsenbord, smiley weggelaten")
    h.schermafdruk("n_02_scene1")
    a = next(x for x in w.screen.areas if x.type == 'VIEW_3D')
    h.muis(a.x + a.width // 2, a.y + a.height // 2)
    yield 0.3
    h.toets('SPACE')
    yield 2.5
    h.controleer(bpy.context.screen.is_animation_playing or len(kern.T.v().frames_gezien) > 10,
                 "spatiebalk speelt de animatie af")
    h.toets('SPACE')
    yield 0.5
    for soort in ('X', 'DEL', 'A', 'G', 'TAB', 'N', 'T', 'F3'):
        h.toets(soort)
        yield 0.2
    h.controleer(w.scene.get("cc_id") == "opblazen" and w.scene.cc_opblazen.naam_obj is not None
                 and w.scene.cc_opblazen.naam_obj.name in w.scene.objects, "X, Delete, G, Tab, N, T en F3 doen niets")
    a = next(x for x in w.screen.areas if x.type == 'VIEW_3D')
    h.controleer(not a.spaces.active.show_region_ui and not a.spaces.active.show_region_toolbar, "geen zijbalken open")
    h.schermafdruk("n_03_na_toetsen")

    # Volgende bezoeker zoals de docent het doet: knop, bevestigen met Enter.
    with bpy.context.temp_override(window=w, screen=w.screen, area=a):
        bpy.ops.comiccon.volgende_bezoeker('INVOKE_DEFAULT')
    yield 1.0
    h.schermafdruk("n_04_bevestigen")
    h.toets('RET')
    yield 2.0
    h.controleer(not kern.T.naam and not any(s.get("cc_id") for s in bpy.data.scenes), "Volgende bezoeker na bevestigen")
    h.schermafdruk("n_05_nieuwe_bezoeker")
    h.typ("Bo")
    h.toets('RET')
    yield 0.5
    h.toets('RET')
    yield lambda: kern.T.actief == 0
    yield 2.0
    h.controleer(kern.T.naam == "Bo", "tweede bezoeker kan meteen typen")
    h.schermafdruk("n_06_tweede_bezoeker")


h.draai(scenario)
