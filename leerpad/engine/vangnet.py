# SPDX-License-Identifier: GPL-3.0-or-later
"""Vangnet: beginbeeld en de momentopname voor *Reset stap* (§2.6, D-11).

Bij elk stapbegin bewaart de motor een kopie van de scene in de tijdelijke map van de student.
*Reset stap* laadt die terug zonder de interface (load_ui=False); de motor zet daarna de
onthulling opnieuw en begint de stap opnieuw.
"""

import bpy
from mathutils import Quaternion, Vector

from .. import platform

# Zoals de fabrieksinstelling van Blender, iets dichterbij.
BEGINBEELD = {"rotatie": (0.7124, 0.4411, 0.2874, 0.4641), "afstand": 15.0, "kijkpunt": (0.0, 0.0, 0.0)}


def zet_beginbeeld(space, les=None):
    instelling = dict(BEGINBEELD)
    instelling.update((les or {}).get("beginbeeld", {}) or {})
    rv3d = space.region_3d
    rv3d.view_perspective = 'PERSP'
    rv3d.view_rotation = Quaternion(instelling["rotatie"]).normalized()
    rv3d.view_distance = instelling["afstand"]
    rv3d.view_location = Vector(instelling["kijkpunt"])


def momentopname_pad():
    map_ = platform.gebruikersmap() / "tmp"
    map_.mkdir(parents=True, exist_ok=True)
    return map_ / "stapbegin.blend"


def bewaar_momentopname(window):
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.save_as_mainfile(filepath=str(momentopname_pad()), copy=True,
                                    check_existing=False, compress=False)


def laad_momentopname(window):
    pad = momentopname_pad()
    if not pad.exists():
        return False
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.wm.open_mainfile(filepath=str(pad), load_ui=False)
    return True
