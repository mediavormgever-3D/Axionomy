# SPDX-License-Identifier: GPL-3.0-or-later
"""Blenama4D: de lesmotor die Blender stap voor stap onthult.

De naam van het pakket staat alleen hier (D-24).
"""

NAAM = "Blenama4D"
VERSIE = "0.5.3"


def register():
    from .engine import motor
    motor.register()


def unregister():
    from .engine import motor
    motor.unregister()
