# SPDX-License-Identifier: GPL-3.0-or-later
"""Axionomy Comic Con-editie: drie korte, begeleide scènes met je eigen naam, in de echte Blender.

Los van de lesmotor in leerpad/: dit pakket gebruikt dezelfde Blender (app/blender) en dezelfde
technieken (app-template, gefilterde interface, sneltoetsen als whitelist), maar heeft geen
hoofdstukken, geen voortgang en geen AI. Zie docs/11-comic-con.md.
"""

NAAM = "Axionomy Comic Con"


def register():
    from . import kern
    kern.register()


def unregister():
    from . import kern
    kern.unregister()
