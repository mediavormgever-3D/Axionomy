# SPDX-License-Identifier: GPL-3.0-or-later
"""Drie ballen die hetzelfde doen, maar elk met een eigen gewicht. Alleen de timing en de vorm verschillen."""

import bmesh
import bpy

from leerpad.engine import predicaten

# Per bal: kleur, grootte en keyframes (frame, hoogte van het midden boven de vloer, afplatting; 0 = rond).
BALLEN = {
    "Bowling": ((0.03, 0.03, 0.05), 0.5, [(1, 3.2, 0), (9, 0.5, 0), (14, 0.95, 0), (19, 0.5, 0), (22, 0.62, 0), (25, 0.5, 0), (72, 0.5, 0)]),
    "Tennis": ((0.75, 0.9, 0.1), 0.45, [(1, 3.6, 0), (13, 0.45, 0.2), (24, 2.7, 0), (34, 0.45, 0.15), (43, 1.7, 0), (51, 0.45, 0.1), (57, 0.95, 0), (63, 0.45, 0), (72, 0.45, 0)]),
    "Beach": ((0.9, 0.2, 0.25), 0.9, [(1, 4.2, 0), (22, 0.9, 0.3), (46, 3.7, 0), (68, 0.9, 0.2), (72, 0.95, 0)]),
}


def _materiaal(naam, kleur, ruw):
    m = bpy.data.materials.new(naam)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kleur, 1)
    b.inputs["Roughness"].default_value = ruw
    return m


def _bal(naam, kleur, straal, x):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=straal)
    for f in bm.faces:
        f.smooth = True
    mesh = bpy.data.meshes.new(naam)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(_materiaal(naam, kleur, 0.25 if naam == "Bowling" else 0.55))
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = (x, 0, straal)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def bouw():
    scene = bpy.context.scene
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(16, 8, 0.1), verts=bm.verts)
    mesh = bpy.data.meshes.new("Floor")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(_materiaal("Vloer", (0.3, 0.32, 0.36), 0.8))
    vloer = bpy.data.objects.new("Floor", mesh)
    vloer.location = (0, 0, -0.05)
    scene.collection.objects.link(vloer)
    for x, (naam, (kleur, straal, sleutels)) in zip((-4.5, 0, 4.5), BALLEN.items()):
        bal = _bal(naam, kleur, straal, x)
        for frame, hoogte, plat in sleutels:
            bal.location = (x, 0, hoogte)
            bal.scale = (1 + plat * 0.6, 1 + plat * 0.6, 1 - plat)
            bal.keyframe_insert("location", frame=frame)
            bal.keyframe_insert("scale", frame=frame)
            if plat:  # vlak voor en na de klap is de bal gewoon rond
                bal.scale = (1, 1, 1)
                bal.keyframe_insert("scale", frame=frame - 3)
                bal.keyframe_insert("scale", frame=frame + 3)
        for bocht in predicaten._bochten(bal):
            for k in bocht.keyframe_points:
                k.select_control_point = k.select_left_handle = k.select_right_handle = False
                if bocht.data_path == "location" and bocht.array_index == 2 and any(k.co.x == s[0] and s[1] == straal for s in sleutels):
                    k.handle_left_type = k.handle_right_type = 'VECTOR'  # op de grond: een harde knik
            bocht.update()
    scene.frame_set(1)
