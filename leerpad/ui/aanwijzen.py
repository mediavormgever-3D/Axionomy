# SPDX-License-Identifier: GPL-3.0-or-later
"""Aanwijzen in 3D: pulserende punten, een doelvak en groeiende lijnen (§2.8).

Dit zijn tekeningen, geen objecten: ze staan niet in de scene en tellen nergens mee.
"""

import math
import time

import bpy
import gpu
from gpu_extras.batch import batch_for_shader
from mathutils import Vector

_handle = None

PUNT = (1.0, 0.75, 0.15, 1.0)
BEKEKEN = (0.40, 0.90, 0.45, 1.0)
DOOS = (0.40, 0.75, 1.0)


def _punten(markeringen, puls):
    shader = gpu.shader.from_builtin('POINT_UNIFORM_COLOR')
    lijn = gpu.shader.from_builtin('POLYLINE_UNIFORM_COLOR')
    region = bpy.context.region
    for m in markeringen:
        plek = Vector(m["plek"])
        kleur = BEKEKEN if m.get("bekeken") else PUNT
        # Stippellijn naar de vloer: zo zie je waar het punt boven (of onder) het grid hangt.
        if abs(plek.z) > 0.01:
            lijn.uniform_float("viewportSize", (region.width, region.height))
            lijn.uniform_float("lineWidth", 1.5)
            lijn.uniform_float("color", (*kleur[:3], 0.6))
            batch_for_shader(lijn, 'LINES', {"pos": [plek, Vector((plek.x, plek.y, 0.0))]}).draw(lijn)
        gpu.state.point_size_set(14 + (0 if m.get("bekeken") else 6 * puls))
        shader.uniform_float("color", kleur)
        batch_for_shader(shader, 'POINTS', {"pos": [plek]}).draw(shader)


def _doos(m, puls):
    midden = Vector(m.get("midden", (0, 0, 0)))
    half = Vector(m.get("grootte", (1, 1, 1)))
    hoeken = [midden + Vector((sx * half.x, sy * half.y, sz * half.z))
              for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    vlakken = ((0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1),
               (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3))
    randen = ((0, 1), (1, 3), (3, 2), (2, 0), (4, 5), (5, 7), (7, 6), (6, 4), (0, 4), (1, 5), (2, 6), (3, 7))
    vlak = gpu.shader.from_builtin('UNIFORM_COLOR')
    vlak.uniform_float("color", (*DOOS, 0.12 + 0.08 * puls))
    batch_for_shader(vlak, 'TRIS', {"pos": hoeken}, indices=vlakken).draw(vlak)
    lijn = gpu.shader.from_builtin('POLYLINE_UNIFORM_COLOR')
    region = bpy.context.region
    lijn.uniform_float("viewportSize", (region.width, region.height))
    lijn.uniform_float("lineWidth", 2.0)
    lijn.uniform_float("color", (*DOOS, 0.9))
    batch_for_shader(lijn, 'LINES', {"pos": hoeken}, indices=randen).draw(lijn)


def _lijn(m):
    lijn = gpu.shader.from_builtin('POLYLINE_UNIFORM_COLOR')
    region = bpy.context.region
    lijn.uniform_float("viewportSize", (region.width, region.height))
    lijn.uniform_float("lineWidth", 3.0)
    lijn.uniform_float("color", m["kleur"])
    batch_for_shader(lijn, 'LINES', {"pos": [m["van"], m["naar"]]}).draw(lijn)


def _teken():
    from ..engine.motor import M
    markeringen = M.markeringen()
    if not markeringen:
        return
    puls = 0.5 + 0.5 * math.sin(time.monotonic() * 4.0)
    gpu.state.blend_set('ALPHA')
    gpu.state.depth_test_set('NONE')
    _punten([m for m in markeringen if m["soort"] == "punt"], puls)
    for m in markeringen:
        if m["soort"] == "lijn":
            _lijn(m)
    gpu.state.depth_test_set('LESS_EQUAL')
    gpu.state.depth_mask_set(False)
    for m in markeringen:
        if m["soort"] == "doos":
            _doos(m, puls)
    gpu.state.depth_mask_set(True)
    gpu.state.depth_test_set('NONE')
    gpu.state.blend_set('NONE')
    gpu.state.point_size_set(1.0)


def register():
    global _handle
    _handle = bpy.types.SpaceView3D.draw_handler_add(_teken, (), 'WINDOW', 'POST_VIEW')


def unregister():
    global _handle
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle, 'WINDOW')
        _handle = None
