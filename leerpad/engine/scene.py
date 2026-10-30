# SPDX-License-Identifier: GPL-3.0-or-later
"""De scene opbouwen: leeg maken, beginscene van een hoofdstuk, objecten maken."""

import bmesh
import bpy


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


def bouw_beginscene(les):
    maak_leeg()
    for item in les.get("beginscene", []) or []:
        if item["soort"] == "kubus":
            maak_kubus(item["naam"], item.get("plek", (0.0, 0.0, 0.0)))
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = None


def undo_punt(window, bericht):
    """Een undo-stap na het opbouwen, anders haalt de eerste Ctrl+Z de beginscene weer weg."""
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.ed.undo_push(message=bericht)
