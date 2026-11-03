# SPDX-License-Identifier: GPL-3.0-or-later
"""Eén huisje met drie groepen lampen. Alleen het licht verandert, en de sfeer helemaal."""

import math

import bmesh
import bpy


def _materiaal(naam, kleur, ruw=0.6, licht=0.0):
    m = bpy.data.materials.new(naam)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kleur, 1)
    b.inputs["Roughness"].default_value = ruw
    if licht:
        b.inputs["Emission Color"].default_value = (*kleur, 1)
        b.inputs["Emission Strength"].default_value = licht
    return m


def _vorm(naam, vul, plek, materiaal):
    bm = bmesh.new()
    vul(bm)
    mesh = bpy.data.meshes.new(naam)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(materiaal)
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = plek
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _blok(sx, sy, sz):
    def vul(bm):
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    return vul


def _kegel(straal, hoogte):
    def vul(bm):
        bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=straal, radius2=0.0, depth=hoogte)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.radians(45), 3, 'Z'))
    return vul


def _lamp(naam, collectie, soort, kracht, kleur, plek, rot=(0, 0, 0)):
    data = bpy.data.lights.new(naam, soort)
    data.energy, data.color = kracht, kleur
    obj = bpy.data.objects.new(naam, data)
    obj.location = plek
    obj.rotation_euler = [math.radians(g) for g in rot]
    collectie.objects.link(obj)


def bouw():
    scene = bpy.context.scene
    _vorm("Floor", _blok(16, 16, 0.1), (0, 0, -0.05), _materiaal("Gras", (0.28, 0.32, 0.22), 0.9))
    _vorm("Walls", _blok(4, 3.2, 2.6), (0, 0, 1.3), _materiaal("Brick", (0.65, 0.42, 0.32)))
    _vorm("Roof", _kegel(3.4, 1.8), (0, 0, 3.5), _materiaal("Tiles", (0.3, 0.14, 0.1)))
    _vorm("Door", _blok(0.9, 0.08, 1.7), (-0.7, -1.62, 0.85), _materiaal("Wood", (0.25, 0.14, 0.07)))
    _vorm("Window", _blok(0.9, 0.08, 0.9), (0.9, -1.62, 1.5), _materiaal("Window light", (1.0, 0.75, 0.4), licht=2.0))
    for i, x in enumerate((-4.5, 4.8)):
        _vorm(f"Tree {i + 1}", _kegel(1.1, 3.2), (x, 1.5, 1.6), _materiaal(f"Leaves {i + 1}", (0.13, 0.3, 0.14)))

    groepen = {naam: bpy.data.collections.new(naam) for naam in ("Day", "Evening", "Creepy")}
    for groep in groepen.values():
        scene.collection.children.link(groep)
    _lamp("Sun", groepen["Day"], 'SUN', 4.0, (1.0, 0.97, 0.9), (5, -5, 9), (45, 10, 35))
    _lamp("Low Sun", groepen["Evening"], 'SUN', 1.0, (1.0, 0.42, 0.15), (-6, -4, 3), (78, 0, -55))
    _lamp("Lantern", groepen["Evening"], 'POINT', 120, (1.0, 0.6, 0.25), (2.2, -3.2, 2.4))
    _lamp("Moon", groepen["Creepy"], 'SUN', 0.5, (0.35, 0.5, 1.0), (4, 5, 8), (-35, 25, 0))
    _lamp("From Below", groepen["Creepy"], 'POINT', 220, (0.25, 0.9, 0.45), (0, -3.4, 0.25))
    for naam in ("Evening", "Creepy"):
        bpy.context.view_layer.layer_collection.children[naam].hide_viewport = True
