# SPDX-License-Identifier: GPL-3.0-or-later
"""De scene opbouwen: leeg maken, beginscene van een hoofdstuk, objecten maken."""

import math

import bmesh
import bpy
from mathutils import Matrix


def maak_leeg():
    """Alle objecten en hun losse meshes weg; de fabrieksscene heeft een kubus, camera en lamp."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)


def maak_kubus(naam, plek=(0.0, 0.0, 0.0), grootte=2.0, onderverdeling=0):
    """Een kubus zoals Add ▸ Mesh ▸ Cube hem maakt (2 m, naam Cube), zonder operator en context.

    `onderverdeling` geeft extra snedes, zodat hij kan buigen (demo's).
    """
    mesh = bpy.data.meshes.new(naam)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=grootte)
    if onderverdeling:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=onderverdeling, use_grid_fill=True)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = plek
    bpy.context.scene.collection.objects.link(obj)
    return obj


def maak_pijl(naam, plek=(0.0, 0.0, 0.0)):
    """Een pijl van 2 m langs de lokale Y-as (om te oefenen met draaien, H04)."""
    mesh = bpy.data.meshes.new(naam)
    bm = bmesh.new()
    naar_y = Matrix.Rotation(-math.pi / 2, 4, 'X')  # de kegel staat langs Z; leg hem langs Y
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.12, radius2=0.12, depth=1.4,
                          matrix=Matrix.Translation((0, -0.3, 0)) @ naar_y)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.35, radius2=0.0, depth=0.6,
                          matrix=Matrix.Translation((0, 0.7, 0)) @ naar_y)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = plek
    bpy.context.scene.collection.objects.link(obj)
    return obj


def bouw_beginscene(les):
    maak_leeg()
    for item in les.get("beginscene", []) or []:
        if item["soort"] == "kubus":
            maak_kubus(item["naam"], item.get("plek", (0.0, 0.0, 0.0)))
        elif item["soort"] == "pijl":
            maak_pijl(item["naam"], item.get("plek", (0.0, 0.0, 0.0)))
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = None


def undo_punt(window, bericht):
    """Een undo-stap na het opbouwen, anders haalt de eerste Ctrl+Z de beginscene weer weg."""
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.ed.undo_push(message=bericht)
