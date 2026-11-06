# SPDX-License-Identifier: GPL-3.0-or-later
"""Sneltoetsen als whitelist (zoals D-06 in de lesmotor): alles uit, behalve wat hieronder staat.

Een bezoeker kan dus niets per ongeluk wissen, verplaatsen of een ander venster openen. Knoppen en
velden werken gewoon: die gaan via de interface, niet via de keymap. Timers (TIMER0/1) blijven aan,
anders loopt het afspelen niet door (D-58). Modale keymaps blijven aan.
"""

import bpy

# operator → toegestaan, in elke keymap.
TOEGESTAAN = {
    "screen.animation_play", "screen.animation_cancel", "screen.frame_offset", "screen.frame_jump",
    "anim.change_frame",                       # klikken en slepen in de Timeline
    "view3d.rotate", "view3d.move", "view3d.zoom", "view3d.dolly", "view3d.view_camera",
    "view3d.ndof_orbit", "view3d.ndof_orbit_zoom", "view3d.ndof_pan", "view3d.ndof_all",
    "view3d.view_center_camera",
    "render.view_cancel", "render.view_show",  # Esc in het render-venster
    "image.view_zoom", "image.view_pan", "image.view_zoom_in", "image.view_zoom_out", "image.view_all",
    "wm.quit_blender", "wm.window_fullscreen_toggle",
}

_origineel = {}


def _bron():
    kcs = bpy.context.window_manager.keyconfigs
    return [kc for kc in (kcs.active, kcs.addon) if kc is not None]


def _mag(kmi):
    return (kmi.type in {"TIMER0", "TIMER1"} or kmi.idname in TOEGESTAAN or kmi.idname.startswith("comiccon."))


def pas_toe():
    for kc in _bron():
        for km in kc.keymaps:
            if km.is_modal:
                continue
            for kmi in km.keymap_items:
                _origineel.setdefault((kc.name, km.name, kmi.id), kmi.active)
                actief = _mag(kmi)
                if kmi.active != actief:
                    kmi.active = actief
    bpy.context.window_manager.keyconfigs.update()


def actieve_items():
    """Wat er in de gebruikers-keymap (die Blender echt gebruikt) nog aan staat, voor de test."""
    uit = []
    for km in bpy.context.window_manager.keyconfigs.user.keymaps:
        if km.is_modal:
            continue
        for kmi in km.keymap_items:
            if kmi.active and kmi.type not in {"TIMER0", "TIMER1"}:
                uit.append((km.name, kmi.idname, kmi.type))
    return uit


def herstel():
    for kc in _bron():
        for km in kc.keymaps:
            for kmi in km.keymap_items:
                actief = _origineel.get((kc.name, km.name, kmi.id))
                if actief is not None and kmi.active != actief:
                    kmi.active = actief
    _origineel.clear()
    bpy.context.window_manager.keyconfigs.update()
