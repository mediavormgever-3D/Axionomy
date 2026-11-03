# SPDX-License-Identifier: GPL-3.0-or-later
"""Een sci-fi-gang die helemaal uit één vorm bestaat: steeds Extrude, en af en toe Scale."""

import bmesh
import bpy

# Dwarsdoorsnede: een rechthoek met schuine hoeken (x, z), met z=0 op de vloer.
PROFIEL = [(-1.6, 0.0), (1.6, 0.0), (2.2, 0.6), (2.2, 2.8), (1.6, 3.4), (-1.6, 3.4), (-2.2, 2.8), (-2.2, 0.6)]
MIDDEN_Z = 1.7

# (lengte, schaal): steeds een stukje gang, dan een ribbel die iets naar binnen springt.
STUKKEN = [(0.0, 1.0)] + [(1.3, 1.0), (0.15, 0.84), (0.25, 0.84), (0.15, 1.0)] * 4 + [(1.3, 1.0)]


def _materiaal(naam, kleur, metaal=0.0, ruw=0.5, licht=0.0):
    m = bpy.data.materials.new(naam)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kleur, 1)
    b.inputs["Metallic"].default_value = metaal
    b.inputs["Roughness"].default_value = ruw
    if licht:
        b.inputs["Emission Color"].default_value = (*kleur, 1)
        b.inputs["Emission Strength"].default_value = licht
    return m


def bouw():
    bm = bmesh.new()
    ringen = []
    y = 0.0
    for lengte, schaal in STUKKEN:
        y += lengte
        ringen.append([bm.verts.new((x * schaal, y, MIDDEN_Z + (z - MIDDEN_Z) * schaal)) for x, z in PROFIEL])
    n = len(PROFIEL)
    for i, (a, b) in enumerate(zip(ringen, ringen[1:])):
        for j in range(n):
            # Van binnenuit gezien: de normalen wijzen de gang in.
            f = bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
            f.material_index = 1 if STUKKEN[i][1] < 1.0 and STUKKEN[i + 1][1] < 1.0 else 0
    bm.faces.new(ringen[-1]).material_index = 2  # de muur aan het eind: die mag de student verder uittrekken
    mesh = bpy.data.meshes.new("Gang")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(_materiaal("Wand", (0.1, 0.12, 0.15), metaal=0.8, ruw=0.35))
    mesh.materials.append(_materiaal("Lichtstreep", (1.0, 0.3, 0.02), licht=1.2))
    mesh.materials.append(_materiaal("Eindmuur", (0.02, 0.25, 0.9), licht=0.8))
    gang = bpy.data.objects.new("Gang", mesh)
    bpy.context.scene.collection.objects.link(gang)
