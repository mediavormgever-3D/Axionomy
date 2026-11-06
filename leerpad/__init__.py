# SPDX-License-Identifier: GPL-3.0-or-later
"""Axionomy: de lesmotor die Blender stap voor stap onthult.

De naam van het pakket staat alleen hier (D-24).
"""

NAAM = "Axionomy"
VERSIE = "0.3.0"


def register():
    from .engine import motor
    motor.register()


def unregister():
    from .engine import motor
    motor.unregister()
