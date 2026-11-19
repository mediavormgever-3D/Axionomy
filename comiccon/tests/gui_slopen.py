# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario scène 2, Slopen: afspelen, wapen, snelheid en explosie, planeet, materiaal, renderen."""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def scenario():
    from comiccon import kern, render
    from comiccon.scenes import slopen
    yield lambda: kern.T.gestart
    yield 1.0
    w = kern.venster()
    kern.start_bezoeker("Willem-Jan")
    yield 2.0
    index = kern.SCENES.index(slopen)
    kern.ga_naar(index)
    yield 2.0
    sc = w.scene
    g = sc.cc_slopen
    h.controleer(sc.get("cc_id") == "slopen", "scène Slopen staat open")
    h.controleer(g.aantal > 300, f"naam is gebouwd uit blokken ({g.aantal})")
    h.controleer(g.kogel_obj is not None and g.kogel_obj.rigid_body.kinematic, "de kogel is Animated")
    v = kern.T.v()
    h.controleer(v.stap == 0, "stap 1")
    h.schermafdruk("s2_01_begin")

    blokken = slopen._blokken(sc)
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= slopen.RAAK - 3
    bewogen = sum(1 for b in blokken if (b.matrix_world.translation - b.location).length > 0.05)
    h.controleer(bewogen == 0, f"vóór de klap staat de naam stil ({bewogen} blokken bewogen)")
    yield lambda: sc.frame_current >= slopen.PIEK
    h.schermafdruk("s2_02_klap")
    bewogen = sum(1 for b in blokken if (b.matrix_world.translation - b.location).length > 0.05)
    h.controleer(bewogen > 50, f"na de klap vliegen blokken ({bewogen})")
    yield lambda: v.stap >= 1
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 1, "afspelen rondt stap 1 af")
    yield 1.5

    g.wapen = "METEORIET"
    yield 1.0
    h.controleer(sc.frame_current == 1, f"na een wijziging terug naar frame 1 (nu {sc.frame_current})")
    h.controleer(g.kogel_obj.data.get("wapen") == "METEORIET", "de kogel is nu een meteoriet")
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.stap >= 2
    yield 0.2
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 2, "wapen + afspelen rondt stap 2 af")

    g.grootte = 1.6
    g.explosie = 120.0
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= slopen.PIEK
    h.schermafdruk("s2_03_explosie")
    yield lambda: v.stap >= 3
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 3, "grootte en explosie + afspelen rondt stap 3 af")
    yield 1.5
    h.schermafdruk("s2_04_planeet_stap")

    g.planeet = "MAAN"
    h.controleer(abs(sc.gravity[2] + 1.62) < 0.01, "Gravity staat op de Maan")
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.stap >= 4
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 4, "planeet + afspelen rondt stap 4 af")
    g.planeet = "AARDE"

    for soort in ("STEEN", "IJS", "GOUD", "GLAS", "SPEELGOED"):
        g.materiaal = soort
        yield 0.4
        if soort != "SPEELGOED":
            h.schermafdruk(f"s2_mat_{soort.lower()}")
    yield lambda: v.stap >= 5
    h.controleer(v.stap == 5, "materiaal rondt stap 5 af")
    for wapen in ("SLOOPKOGEL", "KANONSKOGEL", "BOWLINGBAL"):
        g.wapen = wapen
        yield 0.3
    g.wapen = "SLOOPKOGEL"
    g.explosie = 0.0
    yield 1.5
    h.schermafdruk("s2_05_render_stap")

    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    h.controleer(render.bezig(), "render loopt")
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s2_06_na_render")
    uit = os.environ["COMICCON_UITVOER"]
    bestanden = sorted(os.listdir(uit))
    print("UITVOER", bestanden, flush=True)
    h.controleer(any(b.endswith(".png") for b in bestanden), "plaatje bewaard")
    h.controleer(any(b.endswith(".mp4") for b in bestanden), "filmpje bewaard")
    h.controleer(v.gerenderd and v.stap >= len(slopen.STAPPEN), "renderen rondt de laatste stap af")
    h.sluit_speler()

    kern.volgende_bezoeker()
    yield 1.5
    h.controleer(not any(s.get("cc_id") for s in bpy.data.scenes), "scènes zijn weg na Volgende bezoeker")
    h.controleer(not bpy.data.objects and not bpy.data.meshes, "objecten en meshes zijn weg")
    h.controleer(not bpy.data.collections, "collecties zijn weg")


h.draai(scenario)
