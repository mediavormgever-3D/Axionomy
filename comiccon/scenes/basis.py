# SPDX-License-Identifier: GPL-3.0-or-later
"""Bouwstenen die alle scènes gebruiken: een nieuwe scene, camera, lampen, keyframes, een decor."""

import math

import bpy
import bmesh
from mathutils import Vector

from .. import instellingen


def nieuwe_scene(naam, eind, *, view_transform='AgX', look='None'):
    """Lege scene met Eevee, vaste resolutie, 24 fps en 'elk frame afspelen' (anders slaat Cloth frames over)."""
    oud = bpy.data.scenes.get(naam)
    if oud is not None:
        bpy.data.scenes.remove(oud, do_unlink=True)
    sc = bpy.data.scenes.new(naam)
    r = sc.render
    r.engine = 'BLENDER_EEVEE'
    r.resolution_x, r.resolution_y = instellingen.RESOLUTIE
    r.resolution_percentage = instellingen.RENDER_PROCENT
    r.fps = instellingen.FPS
    r.use_file_extension = True
    sc.frame_start, sc.frame_end = 1, eind
    sc.frame_current = 1
    # Physics moet elk frame uitrekenen; met frames overslaan (de standaard bij afspelen) krijgt Cloth gaten.
    sc.sync_mode = 'NONE'
    sc.eevee.taa_render_samples = instellingen.SAMPLES
    sc.eevee.taa_samples = instellingen.VIEWPORT_SAMPLES
    sc.eevee.use_shadows = True
    sc.view_settings.view_transform = view_transform
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    wereld = bpy.data.worlds.new(naam)
    sc.world = wereld
    return sc


def wereldkleur(sc, kleur, sterkte=1.0):
    w = sc.world
    nodes = w.node_tree.nodes
    nodes.clear()
    uit = nodes.new('ShaderNodeOutputWorld')
    bg = nodes.new('ShaderNodeBackground')
    bg.inputs["Color"].default_value = (*kleur, 1.0)
    bg.inputs["Strength"].default_value = sterkte
    w.node_tree.links.new(bg.outputs["Background"], uit.inputs["Surface"])
    return bg


def doel(sc, naam, plek):
    """Een Empty waar camera en lampen naar kijken (Track To)."""
    e = bpy.data.objects.new(naam, None)
    e.location = plek
    e.empty_display_size = 0.2
    e.hide_render = True
    sc.collection.objects.link(e)
    return e


def kijk_naar(obj, doelobj):
    c = obj.constraints.new('TRACK_TO')
    c.target = doelobj
    c.track_axis = 'TRACK_NEGATIVE_Z'
    c.up_axis = 'UP_Y'
    return c


def camera(sc, naam, plek, doelobj=None, lens=50.0):
    data = bpy.data.cameras.new(naam)
    data.lens = lens
    data.clip_end = 200
    obj = bpy.data.objects.new(naam, data)
    obj.location = plek
    sc.collection.objects.link(obj)
    if doelobj is not None:
        kijk_naar(obj, doelobj)
    sc.camera = obj
    return obj


def lamp(sc, naam, soort, plek, energie, kleur=(1, 1, 1), doelobj=None, grootte=1.0):
    data = bpy.data.lights.new(naam, soort)
    data.energy = energie
    data.color = kleur
    if soort == 'AREA':
        data.size = grootte
    elif soort in {'POINT', 'SPOT'}:
        data.shadow_soft_size = grootte
    obj = bpy.data.objects.new(naam, data)
    obj.location = plek
    sc.collection.objects.link(obj)
    if doelobj is not None:
        kijk_naar(obj, doelobj)
    return obj


def mesh_object(sc, naam, bm):
    me = bpy.data.meshes.new(naam)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(naam, me)
    sc.collection.objects.link(obj)
    return obj


def decor(sc, naam, *, breedte=40.0, diepte_voor=12.0, wand=4.0, hoogte=12.0, straal=3.0, stappen=12):
    """Een fotostudio-achtergrond (cyclorama): vloer die met een ronde bocht overgaat in een wand.

    Vloer op z=0, de wand op y=wand. Zo zie je geen horizon en valt confetti voor een egale achtergrond.
    """
    bm = bmesh.new()
    profiel = [Vector((0, -diepte_voor, 0)), Vector((0, wand - straal, 0))]
    for i in range(1, stappen + 1):
        a = math.radians(90 * i / stappen)
        profiel.append(Vector((0, wand - straal + math.sin(a) * straal, straal - math.cos(a) * straal)))
    profiel.append(Vector((0, wand, hoogte)))
    links = [bm.verts.new((-breedte / 2, p.y, p.z)) for p in profiel]
    rechts = [bm.verts.new((breedte / 2, p.y, p.z)) for p in profiel]
    for i in range(len(profiel) - 1):
        bm.faces.new((links[i], rechts[i], rechts[i + 1], links[i + 1]))
    obj = mesh_object(sc, naam, bm)
    obj.data.shade_smooth()
    return obj


def keyframes(struct, eigenschap, punten, interpolatie=None):
    """punten: [(frame, waarde), ...]. Zet de waarde en een keyframe per punt."""
    for frame, waarde in punten:
        setattr(struct, eigenschap, waarde)
        struct.keyframe_insert(eigenschap, frame=frame)
    if interpolatie:
        id_ = struct.id_data
        for fc in _fcurves(id_):
            for kp in fc.keyframe_points:
                kp.interpolation = interpolatie


def _fcurves(id_):
    """Alle F-Curves van een ID, voor gelaagde actions (Blender 5) en de oude manier."""
    ad = id_.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    if hasattr(act, "layers") and act.layers:
        uit = []
        for laag in act.layers:
            for strip in laag.strips:
                bag = strip.channelbag(ad.action_slot) if ad.action_slot else None
                if bag is not None:
                    uit.extend(bag.fcurves)
        return uit
    return list(getattr(act, "fcurves", []))


def wis_animatie(id_):
    ad = id_.animation_data
    if ad is not None and ad.action is not None:
        act = ad.action
        ad.action = None
        if act.users == 0:
            bpy.data.actions.remove(act)


def verberg_in_render(obj):
    obj.hide_render = True
    obj.visible_camera = False
