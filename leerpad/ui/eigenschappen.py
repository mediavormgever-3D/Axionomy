# SPDX-License-Identifier: GPL-3.0-or-later
"""Het Properties-editor-filter: alleen ontgrendelde tabs en panels (§2.4).

Tabs gaan aan en uit met `SpaceProperties.show_properties_*` (zie onthulling). Panels binnen
een tab filteren we met een eigen poll(). Blender roept poll() alleen aan als die al bestond toen
het panel werd geregistreerd (rna_ui.cc: `pt->poll = have_function ? panel_poll : nullptr`), en de
meeste panels van de Object-tab hebben er geen. Daarom registreren we die panels één keer opnieuw,
met een poll() die eerst kijkt of het panel ontgrendeld is. Bij unregister gaat alles terug.
"""

import bpy

# Tabs (bl_context) waarvan we de panels filteren. Een nieuwe tab hier toevoegen = één regel.
GEFILTERDE_CONTEXTEN = {"object"}

_gepatcht = []   # (klasse, oorspronkelijke poll uit __dict__ of None)


def _interface():
    from ..engine.motor import M
    return M.interface


def _alle_panels(basis=bpy.types.Panel):
    for klasse in basis.__subclasses__():
        yield klasse
        yield from _alle_panels(klasse)


def _diepte(klasse, op_naam):
    diepte, ouder = 0, getattr(klasse, "bl_parent_id", "")
    while ouder and ouder in op_naam and diepte < 10:
        diepte += 1
        ouder = getattr(op_naam[ouder], "bl_parent_id", "")
    return diepte


def _maak_poll(oud):
    def poll(klasse, context):
        if klasse.__name__ not in _interface().panels:
            return False
        if oud is None:
            return True
        return oud.__get__(None, klasse)(context)
    return classmethod(poll)


def register():
    doelen = {k.__name__: k for k in _alle_panels()
              if getattr(k, "bl_space_type", "") == 'PROPERTIES' and getattr(k, "bl_context", "") in GEFILTERDE_CONTEXTEN
              and getattr(k, "is_registered", False)}
    volgorde = sorted(doelen.values(), key=lambda k: _diepte(k, doelen))
    for klasse in reversed(volgorde):          # eerst de kinderen eraf
        bpy.utils.unregister_class(klasse)
    for klasse in volgorde:                    # dan ouders vóór kinderen terug
        oud = klasse.__dict__.get("poll")
        _gepatcht.append((klasse, oud))
        # Een poll() uit een Python-basisklasse (bijv. PropertyPanel) blijft gelden; die van
        # bpy.types.Panel zelf is geen Python-functie en tellen we niet mee.
        geerfd = oud if oud is not None else next(
            (b.__dict__["poll"] for b in klasse.__mro__[1:]
             if "poll" in b.__dict__ and b.__module__ not in ("bpy.types", "bpy_types")), None)
        klasse.poll = _maak_poll(geerfd)
        bpy.utils.register_class(klasse)


def unregister():
    for klasse, _ in reversed(_gepatcht):
        bpy.utils.unregister_class(klasse)
    for klasse, oud in _gepatcht:
        if oud is None:
            del klasse.poll
        else:
            klasse.poll = oud
        bpy.utils.register_class(klasse)
    _gepatcht.clear()
