# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario scène 4, Groeien: afspelen, Object, Density en Scale, Wave, renderen."""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def _aantal(obj, sc):
    try:
        geo = obj.evaluated_get(sc.view_layers[0].depsgraph).evaluated_geometry()
        punten = geo.instances_pointcloud()
        return len(punten.points) if punten is not None else 0
    except Exception as fout:
        print("telling lukte niet:", fout, flush=True)
        return -1


def scenario():
    from comiccon import kern, render
    from comiccon.scenes import groeien
    yield lambda: kern.T.gestart
    yield 1.0
    w = kern.venster()
    kern.start_bezoeker("Ëlla-Joëy")
    yield 2.0
    kern.ga_naar(kern.SCENES.index(groeien))
    yield 2.0
    sc = w.scene
    g = sc.cc_groeien
    h.controleer(sc.get("cc_id") == "groeien", "scène Groeien staat open")
    mod = g.naam_obj.modifiers.get("GeometryNodes")
    h.controleer(mod is not None and mod.node_group is not None, "de naam heeft een Geometry Nodes-modifier")
    v = kern.T.v()
    h.schermafdruk("s4_01_begin")
    h.controleer(_aantal(g.naam_obj, sc) > 0, "er zijn objecten (instances)")

    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= groeien.PIEK
    h.schermafdruk("s4_02_gegroeid")
    yield lambda: v.stap >= 1
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 1, "afspelen rondt stap 1 af")

    for soort in ("MUNTEN", "KRISTALLEN", "BLOEMEN", "DONUTS"):
        g.soort = soort
        yield 0.6
        h.schermafdruk(f"s4_soort_{soort.lower()}")
    yield lambda: v.stap >= 2
    h.controleer(v.stap == 2, "Object kiezen rondt stap 2 af")
    g.soort = "BLOKJES"

    voor = _aantal(g.naam_obj, sc)
    g.density = 900.0
    yield 1.0
    na = _aantal(g.naam_obj, sc)
    h.controleer(na > voor, f"meer Density = meer objecten ({voor} → {na})")
    g.schaal = 1.4
    yield lambda: v.stap >= 3
    h.controleer(v.stap == 3, "Density en Scale ronden stap 3 af")

    g.golf = 0.3
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: sc.frame_current >= groeien.PIEK
    h.schermafdruk("s4_03_golf")
    yield lambda: v.stap >= 4
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)
    h.controleer(v.stap == 4, "Wave + afspelen rondt stap 4 af")
    yield 1.5

    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    h.controleer(render.bezig(), "render loopt")
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s4_04_na_render")
    bestanden = sorted(os.listdir(os.environ["COMICCON_UITVOER"]))
    print("UITVOER", bestanden, flush=True)
    h.controleer(any(b.endswith(".png") for b in bestanden), "plaatje bewaard")
    h.controleer(any(b.endswith(".mp4") for b in bestanden), "filmpje bewaard")
    h.controleer(v.gerenderd and v.stap >= len(groeien.STAPPEN), "renderen rondt de laatste stap af")
    h.sluit_speler()

    kern.volgende_bezoeker()
    yield 1.5
    h.controleer(not any(s.get("cc_id") for s in bpy.data.scenes), "scènes zijn weg na Volgende bezoeker")
    h.controleer(not bpy.data.objects and not bpy.data.meshes, "objecten en meshes zijn weg")
    h.controleer(not bpy.data.node_groups, "node groups zijn weg")


h.draai(scenario)
