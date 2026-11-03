# SPDX-License-Identifier: GPL-3.0-or-later
"""Maak de twee korte videoclips voor H59 (Video Editor): zelf gerenderd, dus geen licentievraag.

    app\\blender\\blender.exe -b --factory-startup --python tools\\textures\\maak_clips.py
"""

import math
from pathlib import Path

import bpy

DOEL = Path(__file__).resolve().parents[2] / "lessen" / "h59-video-editor" / "textures"


def beeld(kleur, beweging):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 48
    scene.eevee.taa_render_samples = 8
    scene.render.image_settings.media_type = 'VIDEO'
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'

    wereld = bpy.data.worlds.new("Wereld")
    wereld.color = (0.05, 0.06, 0.08)
    scene.world = wereld
    camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    camera.location = (0, -8, 2)
    camera.rotation_euler = (math.radians(83), 0, 0)
    scene.collection.objects.link(camera)
    scene.camera = camera
    licht = bpy.data.objects.new("Licht", bpy.data.lights.new("Licht", 'SUN'))
    licht.rotation_euler = (math.radians(50), 0, math.radians(30))
    licht.data.energy = 3.0
    scene.collection.objects.link(licht)
    bpy.ops.mesh.primitive_plane_add(size=30)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(-3, 0, 1))
    bal = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    materiaal = bpy.data.materials.new("Bal")
    materiaal.diffuse_color = (*kleur, 1)
    materiaal.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*kleur, 1)
    bal.data.materials.append(materiaal)
    for frame in range(1, 49, 4):
        scene.frame_set(frame)
        beweging(bal, (frame - 1) / 47)
        bal.keyframe_insert("location")
    scene.frame_set(1)
    return scene


def rol(bal, f):
    bal.location = (-3 + 6 * f, 0, 1)


def stuiter(bal, f):
    bal.location = (3 - 6 * f, 0, 1 + 2.2 * abs(math.sin(f * math.pi * 3)))


def main():
    DOEL.mkdir(parents=True, exist_ok=True)
    for naam, kleur, beweging in (("clip-1", (0.8, 0.25, 0.1), rol), ("clip-2", (0.1, 0.45, 0.8), stuiter)):
        scene = beeld(kleur, beweging)
        scene.render.filepath = str(DOEL / f"{naam}-")
        bpy.ops.render.render(animation=True)
        gemaakt = next(DOEL.glob(f"{naam}-*.mp4"))
        gemaakt.replace(DOEL / f"{naam}.mp4")
    for pad in sorted(DOEL.glob("*.mp4")):
        print(f"{pad.name}: {pad.stat().st_size // 1024} kB")


main()
