# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario scène 2 en 3: alle stappen, renderen, en terug naar scène 1 zonder opnieuw te bouwen."""

import os
import subprocess
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def _speel(w, v, frames=24):
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.afgespeeld(frames)
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)


def scenario():
    from comiccon import kern, render
    yield lambda: kern.T.gestart
    yield 1.0
    w = kern.venster()
    kern.start_bezoeker("Ŵïllem-Jan!")   # tekens die de fonts kennen, en een uitroepteken
    yield 2.0
    h.controleer(kern.T.naam == "Ŵïllem-Jan!", "naam met bijzondere tekens blijft heel")

    # --- scène 2 ---
    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.scene(index=1)
    yield 2.5
    sc = w.scene
    h.controleer(sc.get("cc_id") == "comic", "scène 2 staat open")
    v = kern.T.v()
    h.schermafdruk("s2_01_begin")
    g = sc.cc_comic
    g.stijl = "SCHURK"
    yield lambda: v.stap >= 1
    yield 2.0
    g.lijn = 0.12
    yield lambda: v.stap >= 2
    yield 2.0
    g.effect = "KAPOW!"
    g.onderschrift = "EEN HELD IS GEBOREN!"
    yield lambda: v.stap >= 3
    yield 2.0
    h.controleer(g.geluid_obj.data.body == "KAPOW!", "het geluid verandert in de tekst")
    yield from _speel(w, v)
    yield lambda: v.stap >= 4
    yield 2.0
    h.schermafdruk("s2_02_render_stap")
    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s2_03_na_render")
    h.controleer(v.gerenderd, "stripplaatje gerenderd")
    for stijl in ("RETRO", "MANGA", "HELD"):
        g.stijl = stijl
        yield 1.5
        h.schermafdruk(f"s2_stijl_{stijl.lower()}")

    # --- scène 3 ---
    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.scene(index=2)
    yield 3.0
    sc = w.scene
    h.controleer(sc.get("cc_id") == "film", "scène 3 staat open")
    v = kern.T.v()
    h.schermafdruk("s3_01_begin")
    f = sc.cc_film
    f.genre = "HORROR"
    yield lambda: v.stap >= 1
    yield 2.0
    f.camera = "ORBIT"
    yield from _speel(w, v)
    yield lambda: v.stap >= 2
    yield 2.0
    h.schermafdruk("s3_02_licht_stap")
    f.lichtkleur = (0.2, 1.0, 0.3)
    yield lambda: v.stap >= 3
    yield 2.0
    f.mist = 1.0
    yield lambda: v.stap >= 4
    yield 2.0
    h.schermafdruk("s3_03_render_stap")
    for genre in ("FANTASY", "ACTIE", "SCIFI"):
        f.genre = genre
        yield 2.0
        h.schermafdruk(f"s3_genre_{genre.lower()}")
    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s3_04_na_render")
    subprocess.run(["pkill", "-f", "blender.*-a "], check=False)
    h.controleer(v.gerenderd, "trailer gerenderd")
    bestanden = sorted(os.listdir(os.environ["COMICCON_UITVOER"]))
    print("UITVOER", bestanden, flush=True)
    h.controleer(sum(b.endswith(".png") for b in bestanden) == 2 and sum(b.endswith(".mp4") for b in bestanden) == 1,
                 "twee plaatjes en één filmpje")

    # Terug naar scène 1: die wordt nu pas gebouwd, scène 2 blijft zoals hij was.
    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.scene(index=1)
    yield 2.0
    h.controleer(w.scene.cc_comic.stijl == "HELD", "scène 2 onthoudt de keuzes")
    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.scene(index=0)
    yield 3.0
    h.controleer(w.scene.get("cc_id") == "opblazen", "scène 1 kan ook later")
    h.schermafdruk("s1_later")


h.draai(scenario, max_seconden=1500)
