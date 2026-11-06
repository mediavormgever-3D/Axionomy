# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario scène 1: naam invoeren, afspelen, Pressure, Gravity, materiaal, renderen."""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def scenario():
    from comiccon import kern, render, sneltoetsen
    yield lambda: kern.T.gestart
    yield 1.5
    h.schermafdruk("s1_00_welkom")
    # Het naamvenster staat open; we vullen het niet met echte toetsen, maar via de kern.
    h.controleer(not kern.T.naam, "nog geen naam bij het begin")
    actief = sneltoetsen.actieve_items()
    h.controleer(not any(i[1] in {"object.delete", "wm.search_menu", "transform.translate", "wm.save_mainfile"} for i in actief),
                 "wissen, zoeken, verplaatsen en opslaan staan uit")
    h.controleer(any(i[1] == "screen.animation_play" for i in actief), "afspelen met de spatiebalk staat aan")
    w = kern.venster()
    with bpy.context.temp_override(window=w):
        bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
    kern.start_bezoeker("Daniël")
    yield 2.0
    sc = bpy.context.window.scene
    h.controleer(sc.get("cc_id") == "opblazen", "scène 1 staat open")
    v = kern.T.v()
    h.controleer(v.stap == 0, "stap 1")
    h.schermafdruk("s1_01_begin")

    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.stap >= 1
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 1, "afspelen rondt stap 1 af")
    yield 2.0
    h.schermafdruk("s1_02_pressure_stap")

    sc.cc_opblazen.pressure = 9.0
    yield 1.0
    h.controleer(sc.frame_current == 1, f"na een wijziging terug naar frame 1 (nu {sc.frame_current})")
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.stap >= 2
    yield 0.2
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 2, "Pressure + afspelen rondt stap 2 af")
    sc.cc_opblazen.gravity = 1.0
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.stap >= 3
    yield 3.0
    h.schermafdruk("s1_03_gravity")
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    sc.cc_opblazen.gravity = 0.0
    sc.cc_opblazen.materiaal = "CHROOM"
    yield lambda: v.stap >= 4
    yield 2.5
    h.schermafdruk("s1_04_materiaal")
    for soort in ("GOUD", "SNOEP", "GELEI", "GLITTER", "BALLON"):
        sc.cc_opblazen.materiaal = soort
        yield 0.3
    sc.cc_opblazen.materiaal = "SNOEP"
    yield 1.5
    h.schermafdruk("s1_05_render_stap")

    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    h.controleer(render.bezig(), "render loopt")
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s1_06_na_render")
    uit = os.environ["COMICCON_UITVOER"]
    bestanden = sorted(os.listdir(uit))
    print("UITVOER", bestanden)
    h.controleer(any(b.endswith(".png") for b in bestanden), "plaatje bewaard")
    h.controleer(any(b.endswith(".mp4") for b in bestanden), "filmpje bewaard")
    h.controleer(v.gerenderd and v.stap >= 5, "renderen rondt de laatste stap af")
    import subprocess
    subprocess.run(["pkill", "-f", "blender.*-a "], check=False)  # de speler van het filmpje

    # Volgende bezoeker: alles weg.
    kern.volgende_bezoeker()
    yield 1.5
    h.controleer(not any(s.get("cc_id") for s in bpy.data.scenes), "scènes zijn weg na Volgende bezoeker")
    h.controleer(not bpy.data.objects and not bpy.data.meshes, "objecten en meshes zijn weg")
    h.schermafdruk("s1_07_volgende_bezoeker")


h.draai(scenario)
