# SPDX-License-Identifier: GPL-3.0-or-later
"""Sneltoetsen als whitelist: alles uit, tenzij (keymap, operator) is ontgrendeld (D-06).

We passen de *bron*-keymaps aan (actieve configuratie + add-ons), niet de gebruikers-keymap.
Blender bouwt de gebruikers-keymap telkens opnieuw op uit bron + verschillen; wijzigingen
alleen in de gebruikers-keymap gingen daarbij soms verloren (PoC-bevinding: Node Editor-items
kwamen terug).

Modale keymaps (bijv. bevestigen of annuleren tíjdens het draaien) blijven aan:
die werken alleen binnen een operator die zelf al is toegestaan.
"""

import bpy

# Oorspronkelijke 'active'-waarde per (keyconfig, keymap, item-id), om bij unregister te herstellen.
_origineel = {}


def _bron_keyconfigs():
    kcs = bpy.context.window_manager.keyconfigs
    return [kc for kc in (kcs.active, kcs.addon) if kc is not None]


def pas_whitelist_toe(toegestaan):
    for kc in _bron_keyconfigs():
        for km in kc.keymaps:
            if km.is_modal:
                continue
            for kmi in km.keymap_items:
                _origineel.setdefault((kc.name, km.name, kmi.id), kmi.active)
                actief = (km.name, kmi.idname) in toegestaan
                if kmi.active != actief:
                    kmi.active = actief
    # Gebruikers-keymap nu meteen opnieuw opbouwen, zodat de audit de echte toestand ziet.
    bpy.context.window_manager.keyconfigs.update()


def actieve_items():
    """Alle actieve, niet-modale items in de gebruikers-keymap (die Blender echt gebruikt)."""
    items = []
    for km in bpy.context.window_manager.keyconfigs.user.keymaps:
        if km.is_modal:
            continue
        for kmi in km.keymap_items:
            if kmi.active:
                items.append({
                    "keymap": km.name,
                    "operator": kmi.idname,
                    "toets": kmi.type,
                    "shift": kmi.shift,
                    "ctrl": kmi.ctrl,
                    "alt": kmi.alt,
                })
    return items


def herstel():
    for kc in _bron_keyconfigs():
        for km in kc.keymaps:
            for kmi in km.keymap_items:
                actief = _origineel.get((kc.name, km.name, kmi.id))
                if actief is not None and kmi.active != actief:
                    kmi.active = actief
    _origineel.clear()
    bpy.context.window_manager.keyconfigs.update()
