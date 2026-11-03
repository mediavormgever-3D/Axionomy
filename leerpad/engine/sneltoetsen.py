# SPDX-License-Identifier: GPL-3.0-or-later
"""Sneltoetsen als whitelist: alles uit, tenzij een ontgrendeld UI-element het toestaat (D-06).

Een toets-beschrijving uit het UI-register kiest keymap-items op keymap, operator en
eventueel toets, waarde en modifiers. Modifiers die niet genoemd worden, moeten uit staan:
`{keymap: 3D View, operator: view3d.select, toets: LEFTMOUSE}` zet alleen gewoon klikken aan,
niet Shift-klik of Alt-klik.

We passen de *bron*-keymaps aan (actieve configuratie + add-ons) en bouwen daarna de
gebruikers-keymap opnieuw op; alleen de gebruikers-keymap aanpassen ging soms verloren
(PoC-bevinding B3). Modale keymaps blijven aan: die werken alleen binnen een operator die
zelf al is toegestaan, bijvoorbeeld X/Y/Z en Esc tijdens G.

Items op TIMER0 en TIMER1 blijven ook altijd aan. Dat is geen invoer van de student maar Blenders
eigen motor: `screen.animation_step` laat de frames lopen tijdens het afspelen, `view2d.smoothview`
en `view3d.smoothview` laten een beeld (bijv. Home) vloeiend verspringen. Zonder die items bleef de
Shader Editor na Home ver uitgezoomd (gemeten). Andere timers blijven dicht, zoals ze altijd waren:
we hebben ze niet nodig, en met `screen.region_blend` (TIMERREGION) aan zagen we een crash (D-58).
"""

import bpy

# Oorspronkelijke 'active'-waarde per (keyconfig, keymap, item-id), om bij unregister te herstellen.
_origineel = {}


def _bron_keyconfigs():
    kcs = bpy.context.window_manager.keyconfigs
    return [kc for kc in (kcs.active, kcs.addon) if kc is not None]


def _past(km_naam, kmi, toets):
    keymaps = toets["keymap"] if isinstance(toets["keymap"], list) else [toets["keymap"]]
    if km_naam not in keymaps or kmi.idname != toets["operator"]:
        return False
    if "toets" in toets and kmi.type != toets["toets"]:
        return False
    if "waarde" in toets and kmi.value != toets["waarde"]:
        return False
    if toets.get("elke_modifier"):
        return True
    if kmi.any:
        return False
    return all(int(getattr(kmi, mod)) == (1 if toets.get(mod) else 0) for mod in ("shift", "ctrl", "alt"))


def systeem(kmi):
    """Een item dat Blender zelf afvuurt (timers), geen toets of muisknop van de student."""
    return kmi.type in {"TIMER0", "TIMER1"}


def toegestaan(km_naam, kmi, toetsen):
    return any(_past(km_naam, kmi, toets) for toets in toetsen)


def pas_whitelist_toe(toetsen):
    for kc in _bron_keyconfigs():
        for km in kc.keymaps:
            if km.is_modal:
                continue
            for kmi in km.keymap_items:
                _origineel.setdefault((kc.name, km.name, kmi.id), kmi.active)
                actief = systeem(kmi) or toegestaan(km.name, kmi, toetsen)
                if kmi.active != actief:
                    kmi.active = actief
    # Gebruikers-keymap nu meteen opnieuw opbouwen, zodat de audit de echte toestand ziet.
    bpy.context.window_manager.keyconfigs.update()


def actieve_items():
    """Alle actieve, niet-modale items in de gebruikers-keymap (die Blender echt gebruikt), zonder
    de timer-items die altijd aan staan: die zijn geen invoer van de student."""
    items = []
    for km in bpy.context.window_manager.keyconfigs.user.keymaps:
        if km.is_modal:
            continue
        for kmi in km.keymap_items:
            if kmi.active and not systeem(kmi):
                items.append({"keymap": km.name, "operator": kmi.idname, "toets": kmi.type,
                              "waarde": kmi.value, "shift": int(kmi.shift), "ctrl": int(kmi.ctrl),
                              "alt": int(kmi.alt)})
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
