# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenario scène 5, Vuur: afspelen, kleur, Fuel en Vorticity, wind, renderen, cache op de goede plek."""

import os
import sys
import tempfile

import bpy

sys.path.insert(0, os.path.dirname(__file__))
import gui_hulp as h  # noqa: E402


def _speel(w, v, stap):
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_play()
    yield lambda: v.stap >= stap
    with bpy.context.temp_override(window=w):
        bpy.ops.screen.animation_cancel(restore_frame=False)


def scenario():
    from comiccon import kern, render
    from comiccon.scenes import vuur
    yield lambda: kern.T.gestart
    yield 1.0
    w = kern.venster()
    kern.start_bezoeker("Daniël")
    yield 2.0
    kern.ga_naar(kern.SCENES.index(vuur))
    yield 2.0
    sc = w.scene
    g = sc.cc_vuur
    h.controleer(sc.get("cc_id") == "vuur", "scène Vuur staat open")
    d = vuur._fluid(g.domein_obj).domain_settings
    cache = os.path.abspath(d.cache_directory)
    h.controleer(cache.startswith(os.path.abspath(tempfile.gettempdir())), f"cache in de tijdelijke map ({cache})")
    v = kern.T.v()
    h.schermafdruk("s5_01_begin")

    yield from _speel(w, v, 1)
    h.controleer(v.stap == 1, "afspelen rondt stap 1 af")
    h.schermafdruk("s5_02_brandt")
    h.controleer(os.path.isdir(cache) and any(os.scandir(cache)), "er staat cache op schijf")

    for soort in ("BLAUW", "GROEN", "PAARS"):
        g.soort = soort
        yield 0.8
        h.schermafdruk(f"s5_kleur_{soort.lower()}")
    yield lambda: v.stap >= 2
    h.controleer(v.stap == 2, "kleur kiezen rondt stap 2 af")
    g.soort = "KAMPVUUR"

    g.fuel = 3.5
    g.vorticity = 1.6
    yield 1.0
    h.controleer(sc.frame_current == 1, f"na een wijziging terug naar frame 1 (nu {sc.frame_current})")
    yield from _speel(w, v, 3)
    h.controleer(v.stap == 3, "Fuel en Vorticity + afspelen ronden stap 3 af")

    g.wind = 6.0
    yield from _speel(w, v, 4)
    h.schermafdruk("s5_03_wind")
    h.controleer(v.stap == 4, "wind + afspelen rondt stap 4 af")
    yield 1.0

    with bpy.context.temp_override(window=w):
        bpy.ops.comiccon.render()
    yield 1.0
    h.controleer(render.bezig(), "render loopt")
    yield lambda: not render.bezig()
    yield 2.0
    h.schermafdruk("s5_04_na_render")
    bestanden = sorted(os.listdir(os.environ["COMICCON_UITVOER"]))
    print("UITVOER", bestanden, flush=True)
    h.controleer(any(b.endswith(".png") for b in bestanden), "plaatje bewaard")
    h.controleer(any(b.endswith(".mp4") for b in bestanden), "filmpje bewaard")
    h.controleer(v.gerenderd and v.stap >= len(vuur.STAPPEN), "renderen rondt de laatste stap af")
    h.sluit_speler()

    kern.volgende_bezoeker()
    yield 1.5
    h.controleer(not any(s.get("cc_id") for s in bpy.data.scenes), "scènes zijn weg na Volgende bezoeker")
    h.controleer(not bpy.data.objects and not bpy.data.meshes, "objecten en meshes zijn weg")


h.draai(scenario)
