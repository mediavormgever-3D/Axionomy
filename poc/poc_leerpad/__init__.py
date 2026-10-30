# SPDX-License-Identifier: GPL-3.0-or-later
"""Proof of concept van de lesmotor (Bouwfase 0, D-25).

Lege viewport met alleen het grid; met de knop in de leerpadbalk ontgrendel je
één stap: de X-as en rondkijken met de middelste muisknop.
"""

import bpy
from bpy.app.handlers import persistent

from . import balk, onthulling, sneltoetsen, stappen


def pas_toe():
    toetsen, overlay = stappen.ontgrendeld()
    for window in bpy.context.window_manager.windows:
        onthulling.zet_scherm(window, overlay)
    sneltoetsen.pas_whitelist_toe(toetsen)
    balk.ververs()


def ga_naar(stap):
    stappen.toestand["stap"] = max(0, min(stap, len(stappen.STAPPEN) - 1))
    pas_toe()


def _start():
    wm = bpy.context.window_manager
    if not wm.windows:
        return 0.1  # Nog geen venster: straks opnieuw proberen.
    onthulling.maak_scene_leeg()
    for window in wm.windows:
        onthulling.maak_layout(window)
    pas_toe()
    stappen.toestand["klaar"] = True
    return None


def _plan_start():
    stappen.toestand["klaar"] = False
    if not bpy.app.timers.is_registered(_start):
        bpy.app.timers.register(_start, first_interval=0.0)


@persistent
def _na_laden(_dummy):
    # Een ander bestand geladen (bijv. door slepen): alles opnieuw dichtzetten.
    _plan_start()


def register():
    onthulling.zet_voorkeuren()
    balk.register(ga_naar)
    bpy.app.handlers.load_post.append(_na_laden)
    _plan_start()


def unregister():
    if _na_laden in bpy.app.handlers.load_post:
        bpy.app.handlers.load_post.remove(_na_laden)
    if bpy.app.timers.is_registered(_start):
        bpy.app.timers.unregister(_start)
    sneltoetsen.herstel()
    balk.unregister()
