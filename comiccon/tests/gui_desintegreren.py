# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario scène 3, Desintegreren: afspelen, Force Field, Number en richting, materiaal, renderen."""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def scenario():
    from comiccon import kern, render
    from comiccon.scenes import desintegreren as des
    yield lambda: kern.T.gestart
    yield 1.0
    w = kern.venster()
    kern.start_bezoeker("Daniël")
    yield 2.0
    kern.ga_naar(kern.SCENES.index(des))
    yield 2.0
    sc = w.scene
    g = sc.cc_desintegreren
    h.controleer(sc.get("cc_id") == "desintegreren", "scène Desintegreren staat open")
    h.controleer(g.vlakken > 1000, f"de naam heeft genoeg vlakjes ({g.vlakken})")
    h.controleer(any(m.type == 'EXPLODE' for m in g.naam_obj.modifiers), "de naam heeft een Explode-modifier")
    v = kern.T.v()
    h.controleer(v.stap == 0, "stap 1")
    h.schermafdruk("s3_01_begin")

    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= des.PIEK
    h.schermafdruk("s3_02_golf")
    yield lambda: v.stap >= 1
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 1, "afspelen rondt stap 1 af")
    yield 1.5

    g.veld = "ZWART_GAT"
    yield 1.0
    h.controleer(sc.frame_current == 1, f"na een wijziging terug naar frame 1 (nu {sc.frame_current})")
    h.controleer(g.veld_obj.field.strength < 0, "zwart gat: negatieve Strength")
    h.controleer(not g.gat_obj.hide_render, "het zwarte gat is te zien")
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= des.PIEK
    h.schermafdruk("s3_03_zwart_gat")
    yield lambda: v.stap >= 2
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 2, "Force Field + afspelen rondt stap 2 af")
    for veld in ("VORTEX", "TURBULENCE", "WIND"):
        g.veld = veld
        yield 0.3
    yield 1.0

    g.aantal = 600
    g.richting = "ONDER"
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= des.PIEK
    h.schermafdruk("s3_04_onder_grof")
    yield lambda: v.stap >= 3
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 3, "Number en richting + afspelen rondt stap 3 af")
    for richting in ("RECHTS", "BOVEN", "LINKS"):
        g.richting = richting
        yield 0.3

    g.materiaal = "GOUD"
    g.gloed = (0.1, 0.6, 1.0)
    yield lambda: v.stap >= 4
    h.controleer(v.stap == 4, "materiaal rondt stap 4 af")
    for soort in ("CHROOM", "MARMER", "STEEN"):
        g.materiaal = soort
        yield 0.3
    g.materiaal = "GOUD"
    yield 1.5
    h.schermafdruk("s3_05_render_stap")

    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    h.controleer(render.bezig(), "render loopt")
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s3_06_na_render")
    bestanden = sorted(os.listdir(os.environ["COMICCON_UITVOER"]))
    print("UITVOER", bestanden, flush=True)
    h.controleer(any(b.endswith(".png") for b in bestanden), "plaatje bewaard")
    h.controleer(any(b.endswith(".mp4") for b in bestanden), "filmpje bewaard")
    h.controleer(v.gerenderd and v.stap >= len(des.STAPPEN), "renderen rondt de laatste stap af")
    h.sluit_speler()

    kern.volgende_bezoeker()
    yield 1.5
    h.controleer(not any(s.get("cc_id") for s in bpy.data.scenes), "scènes zijn weg na Volgende bezoeker")
    h.controleer(not bpy.data.objects and not bpy.data.meshes, "objecten en meshes zijn weg")


h.draai(scenario)
