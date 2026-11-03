# SPDX-License-Identifier: GPL-3.0-or-later
"""De scene opbouwen: leeg maken, beginscene van een hoofdstuk, objecten maken."""

import math

import bmesh
import bpy
from mathutils import Matrix


def maak_leeg(instellingen_terug=True):
    """Alle objecten, losse meshes en collections weg; de fabrieksscene heeft een kubus, camera,
    lamp en een collection "Collection". Instellingen die een vorig hoofdstuk kan hebben veranderd
    (3D Cursor, pivot, oriëntatie) gaan terug naar de fabrieksstand."""
    if bpy.context.screen is not None and bpy.context.screen.is_animation_playing:
        bpy.ops.screen.animation_cancel(restore_frame=False)  # een nieuwe simulatie moet op frame 1 beginnen
    if bpy.context.scene.sequence_editor is not None:
        bpy.context.scene.sequence_editor_clear()
    bpy.context.scene.compositing_node_group = None
    if bpy.context.scene.rigidbody_world is not None:  # anders blijft de vorige simulatie meerekenen
        bpy.ops.rigidbody.world_remove()
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)
    for soort in (bpy.data.cameras, bpy.data.lights, bpy.data.actions, bpy.data.materials, bpy.data.curves,
                  bpy.data.armatures, bpy.data.node_groups, bpy.data.particles):
        for blok in list(soort):
            if blok.users == 0:
                soort.remove(blok)
    for afbeelding in list(bpy.data.images):  # textures uit een vorig hoofdstuk; Render Result blijft
        if afbeelding.users == 0 and afbeelding.type not in {'RENDER_RESULT', 'COMPOSITING'}:
            bpy.data.images.remove(afbeelding)
    bpy.context.scene.frame_set(1)
    if not instellingen_terug:
        return
    scene = bpy.context.scene
    scene.cursor.location = (0.0, 0.0, 0.0)
    scene.cursor.rotation_euler = (0.0, 0.0, 0.0)
    scene.tool_settings.transform_pivot_point = "MEDIAN_POINT"
    scene.transform_orientation_slots[0].type = "GLOBAL"


def maak_kubus(naam, plek=(0.0, 0.0, 0.0), grootte=2.0, onderverdeling=0):
    """Een kubus zoals Add ▸ Mesh ▸ Cube hem maakt (2 m, naam Cube), zonder operator en context.

    `onderverdeling` geeft extra snedes, zodat hij kan buigen (demo's).
    """
    mesh = bpy.data.meshes.new(naam)
    bm = _nieuwe_bmesh()
    bmesh.ops.create_cube(bm, size=grootte, calc_uvs=True)
    if onderverdeling:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=onderverdeling, use_grid_fill=True)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = plek
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _nieuwe_bmesh():
    """Een bmesh met een UV-map, zoals Blenders eigen vormen: een Image Texture heeft die nodig."""
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    return bm


def maak_pijl(naam, plek=(0.0, 0.0, 0.0)):
    """Een pijl van 2 m langs de lokale Y-as (om te oefenen met draaien, H04)."""
    mesh = bpy.data.meshes.new(naam)
    bm = _nieuwe_bmesh()
    naar_y = Matrix.Rotation(-math.pi / 2, 4, 'X')  # de kegel staat langs Z; leg hem langs Y
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.12, radius2=0.12, depth=1.4, calc_uvs=True,
                          matrix=Matrix.Translation((0, -0.3, 0)) @ naar_y)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.35, radius2=0.0, depth=0.6, calc_uvs=True,
                          matrix=Matrix.Translation((0, 0.7, 0)) @ naar_y)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = plek
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _maak_mesh(naam, plek, vul):
    mesh = bpy.data.meshes.new(naam)
    bm = _nieuwe_bmesh()
    vul(bm)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(naam, mesh)
    obj.location = plek
    bpy.context.scene.collection.objects.link(obj)
    return obj


def maak_plank(naam, plek=(0.0, 0.0, 0.0), afmeting=(2.0, 0.5, 0.1)):
    """Een balk met de gegeven afmetingen (X, Y, Z in meters), origin in het midden."""
    return _maak_mesh(naam, plek, lambda bm: bmesh.ops.create_cube(
        bm, size=1.0, matrix=Matrix.Diagonal((*afmeting, 1.0)), calc_uvs=True))


def maak_bol(naam, plek=(0.0, 0.0, 0.0)):
    """Zoals Add ▸ Mesh ▸ UV Sphere (straal 1 m)."""
    return _maak_mesh(naam, plek, lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0, calc_uvs=True))


def maak_klei(naam, plek=(0.0, 0.0, 0.0), onderverdeling=5, bobbels=False):
    """Een fijne, gladde bol om in te boetseren (H45), of al bobbelig als een gesculpte rots (H46)."""
    def bouw(bm):
        bmesh.ops.create_icosphere(bm, subdivisions=onderverdeling, radius=1.5)
        for vertex in bm.verts if bobbels else ():
            x, y, z = vertex.co
            vertex.co *= 1.0 + 0.18 * math.sin(3.1 * x) * math.sin(2.7 * y) + 0.1 * math.sin(5.3 * z + x)
        for vlak in bm.faces:
            vlak.smooth = True
    return _maak_mesh(naam, plek, bouw)


def maak_doek(naam, plek=(0.0, 0.0, 0.0), delen=40, grootte=4.0):
    """Een vierkant vlak met genoeg punten om te kunnen plooien (H54)."""
    def bouw(bm):
        bmesh.ops.create_grid(bm, x_segments=delen, y_segments=delen, size=grootte / 2.0)
        for vlak in bm.faces:
            vlak.smooth = True
    return _maak_mesh(naam, plek, bouw)


def maak_cilinder(naam, plek=(0.0, 0.0, 0.0)):
    """Zoals Add ▸ Mesh ▸ Cylinder (straal 1 m, hoogte 2 m)."""
    return _maak_mesh(naam, plek, lambda bm: bmesh.ops.create_cone(
        bm, cap_ends=True, segments=32, radius1=1.0, radius2=1.0, depth=2.0, calc_uvs=True))


def maak_buis(naam, plek=(0.0, 0.0, 0.0), hoogte=4.0, ringen=16, straal=0.4):
    """Een staande buis met veel ringen, die netjes kan buigen. De origin zit onderaan."""
    def vul(bm):
        kring = []
        for r in range(ringen + 1):
            z = hoogte * r / ringen
            kring.append([bm.verts.new((straal * math.cos(2 * math.pi * i / 16), straal * math.sin(2 * math.pi * i / 16), z))
                          for i in range(16)])
        for r in range(ringen):
            for i in range(16):
                j = (i + 1) % 16
                bm.faces.new((kring[r][i], kring[r][j], kring[r + 1][j], kring[r + 1][i]))
        bm.faces.new(list(reversed(kring[0])))
        bm.faces.new(kring[-1])
    return _maak_mesh(naam, plek, vul)


def zet_beweging(obj, beweging):
    """Keyframes op de plek: [[frame, x, y, z], ...]. Geen enkel keyframe is geselecteerd."""
    for frame, x, y, z in beweging:
        obj.location = (x, y, z)
        obj.keyframe_insert("location", frame=frame)
    anim = obj.animation_data
    if anim is None or anim.action is None:
        return
    for laag in anim.action.layers:
        for strip in laag.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:
                        k.select_control_point = k.select_left_handle = k.select_right_handle = False


def laad_textuur(naam):
    """`raster` is Blenders eigen Color Grid; anders een bestand uit lessen/*/textures/."""
    if naam == "raster":
        beeld = bpy.data.images.new("Raster", 1024, 1024)
        beeld.generated_type = 'COLOR_GRID'
        return beeld
    from .lesloader import LESSENMAP
    pad = next(iter(LESSENMAP.glob(f"*/textures/{naam}")), None)
    return bpy.data.images.load(str(pad), check_existing=True) if pad else None


def maak_materiaal(obj, naam=None, kleur=None, metallic=None, roughness=None, textuur=None, gloed=None):
    """Geef `obj` een nieuw materiaal (Principled BSDF), zoals de knop New in de Material-tab.

    Geen node is geselecteerd of actief, zodat een stap "klik op de node" echt een klik vraagt.
    Met `textuur` hangt er ook een Image Texture aan Base Color.
    """
    mat = bpy.data.materials.new(naam or obj.name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is not None:
        if kleur is not None:
            bsdf.inputs["Base Color"].default_value = (*kleur, 1.0)
        if metallic is not None:
            bsdf.inputs["Metallic"].default_value = metallic
        if roughness is not None:
            bsdf.inputs["Roughness"].default_value = roughness
        if gloed is not None:  # een lichtgevend voorwerp, bijv. om Glare te zien (H58)
            bsdf.inputs["Emission Color"].default_value = (*(kleur or (1.0, 1.0, 1.0)), 1.0)
            bsdf.inputs["Emission Strength"].default_value = gloed
    beeld = laad_textuur(textuur) if textuur else None
    if beeld is not None and bsdf is not None:
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = beeld
        node.location = (bsdf.location.x - 320, bsdf.location.y)
        mat.node_tree.links.new(node.outputs["Color"], bsdf.inputs["Base Color"])
    for node in mat.node_tree.nodes:
        node.select = False
    mat.node_tree.nodes.active = None
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return mat


def bouw_beginscene(les, instellingen_terug=True, erbij=None):
    """De beginscene van een hoofdstuk. Met `instellingen_terug=False` (een verse scene binnen een
    hoofdstuk) blijven 3D Cursor, Pivot Point en oriëntatie zoals de student ze net zette. `erbij`
    zijn extra objecten, bijv. een tweede mes voor een eindopdracht."""
    maak_leeg(instellingen_terug)
    for item in (les.get("beginscene", []) or []) + (erbij or []):
        plek = item.get("plek", (0.0, 0.0, 0.0))
        if item["soort"] == "kubus":
            obj = maak_kubus(item["naam"], plek)
        elif item["soort"] == "pijl":
            obj = maak_pijl(item["naam"], plek)
        elif item["soort"] == "plank":
            obj = maak_plank(item["naam"], plek, item.get("afmeting", (2.0, 0.5, 0.1)))
        elif item["soort"] == "bol":
            obj = maak_bol(item["naam"], plek)
        elif item["soort"] == "buis":
            obj = maak_buis(item["naam"], plek)
        elif item["soort"] == "doek":
            obj = maak_doek(item["naam"], plek)
        elif item["soort"] == "klei":
            obj = maak_klei(item["naam"], plek, item.get("onderverdeling", 5), item.get("bobbels", False))
        elif item["soort"] == "camera":
            obj = bpy.data.objects.new(item["naam"], bpy.data.cameras.new(item["naam"]))
            obj.location = plek
            bpy.context.scene.collection.objects.link(obj)
            bpy.context.scene.camera = obj
        elif item["soort"] == "licht":
            licht = bpy.data.lights.new(item["naam"], item.get("type", "POINT"))
            licht.energy = item.get("energie", 1000.0)
            obj = bpy.data.objects.new(item["naam"], licht)
            obj.location = plek
            bpy.context.scene.collection.objects.link(obj)
        else:
            obj = maak_cilinder(item["naam"], plek)
        if "rotatie" in item:
            obj.rotation_euler = [math.radians(g) for g in item["rotatie"]]
        if "schaal" in item:
            obj.scale = item["schaal"]
        if "materiaal" in item:
            maak_materiaal(obj, **item["materiaal"])
        if "beweging" in item:
            zet_beweging(obj, item["beweging"])
        if item.get("botsing"):  # deeltjes stuiteren erop in plaats van er dwars doorheen te vallen
            obj.modifiers.new("Collision", 'COLLISION')
        if "oorsprong" in item:  # draaipunt: de mesh schuift, `plek` blijft de plek van het draaipunt
            obj.data.transform(Matrix.Translation([-w for w in item["oorsprong"]]))
        if "ouder" in item:  # lokaal: `plek` is ten opzichte van de ouder
            obj.parent = bpy.data.objects[item["ouder"]]
        if item.get("omgedraaid"):  # een paar vlakken binnenstebuiten, om normalen te oefenen (H21)
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:item["omgedraaid"]])
            bm.to_mesh(obj.data)
            bm.free()
    if les.get("compositor"):
        maak_compositor(bpy.context.scene)
    for obj in bpy.context.scene.objects:
        obj.select_set(False)
    bpy.context.view_layer.objects.active = None


def maak_compositor(scene):
    """Hetzelfde schema als de knop New in de Compositor: Render Layers rechtstreeks naar de uitvoer.

    Die knop staat in de header, en die blijft dicht (zie onthulling.zet_scherm).
    """
    groep = bpy.data.node_groups.new("Compositor", 'CompositorNodeTree')
    groep.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    lagen = groep.nodes.new("CompositorNodeRLayers")
    uit = groep.nodes.new("NodeGroupOutput")
    lagen.location, uit.location = (-300, 0), (200, 0)
    groep.links.new(lagen.outputs["Image"], uit.inputs[0])
    scene.compositing_node_group = groep


def zet_render(scene, instelling):
    """Render-instellingen van een hoofdstuk. Uitvoer gaat naar Afbeeldingen\\Blenama4D (Canvas, D-19)."""
    from .. import platform
    instelling = instelling or {}
    render = scene.render
    render.engine = 'BLENDER_EEVEE'
    # Cycles staat standaard op 4096 samples. Een student die het getal vergeet, moet niet uren wachten.
    if hasattr(scene, "cycles"):
        scene.cycles.samples = 128
        scene.cycles.time_limit = 60.0
    render.resolution_percentage = instelling.get("procent", 50)
    scene.frame_start = 1
    scene.frame_end = instelling.get("eind_frame", 250)
    render.fps = 24
    map_ = platform.afbeeldingenmap()
    map_.mkdir(parents=True, exist_ok=True)
    # Blender 5: eerst het soort media kiezen; de video-formaten staan niet meer tussen de beeldformaten.
    if instelling.get("video"):
        render.image_settings.media_type = 'VIDEO'
        render.image_settings.file_format = 'FFMPEG'
        render.ffmpeg.format = 'MPEG4'
        render.ffmpeg.codec = 'H264'
        render.filepath = str(map_ / "animatie-")
    else:
        render.image_settings.media_type = 'IMAGE'
        render.image_settings.file_format = 'PNG'
        render.filepath = str(map_ / "render-")


def kopieer_textures(les):
    """Textures tot en met dit hoofdstuk (mappen `textures/`) naar Afbeeldingen/Blenama4D/Textures.

    Daar opent *Open* in een Image Texture-node (filepaths.texture_directory, zie onthulling).
    Een bestand dat er al staat, blijft staan: de student kan het hebben aangepast.
    """
    import shutil
    from .. import platform
    from .lesloader import LESSENMAP
    bronnen = [p for p in LESSENMAP.glob("h*/textures") if p.parent.name[:3] <= les["id"][:3]]
    if not bronnen:
        return
    doel = platform.texturemap()
    doel.mkdir(parents=True, exist_ok=True)
    for bron in bronnen:  # ook die van eerdere hoofdstukken: met de knop Hoofdstukken sla je ze misschien over
        for bestand in bron.iterdir():
            if bestand.is_file() and not (doel / bestand.name).exists():
                shutil.copyfile(bestand, doel / bestand.name)


def na_opbouw(window, bericht):
    """Na het (opnieuw) opbouwen van de scene: een undo-stap en meteen tekenen.

    Zonder undo-stap haalt de eerste Ctrl+Z de beginscene weer weg. Meteen tekenen voorkomt een
    crash: de Outliner bouwt zijn regels pas opnieuw op als hij tekent, en tot dan wijst een regel
    nog naar het weggegooide object. Een klik daarop (outliner.item_activate) liet Blender
    crashen (gemeten; EXCEPTION_ACCESS_VIOLATION in BKE_scene_object_base_flag_sync_from_base).
    """
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.ed.undo_push(message=bericht)
        bpy.ops.wm.redraw_timer(type='DRAW_WIN', iterations=1)
