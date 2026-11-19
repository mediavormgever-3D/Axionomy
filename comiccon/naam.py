# SPDX-License-Identifier: GPL-3.0-or-later
"""Van een getypte naam naar 3D: tekst, mesh en (voor physics) een gelijkmatig net via Remesh.

Alles gaat via data en de depsgraph, zonder bpy.ops: dat werkt ook vanuit een timer en in de
achtergrond, en het hangt niet af van welk venster of welke scene actief is.
"""

import math

import bpy
from mathutils import Matrix, Vector

from . import paden
from .instellingen import MAX_NAAM

# Tekens die in Titan One en Anton staan (gemeten met fontTools toen ook Luckiest Guy meedeed; die
# had de kleinste set, dus deze lijst is aan de veilige kant). Zie docs/11-comic-con.md.
TEKENS = "!&'-.0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzª²³µ¹º¼½¾ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþÿĀāĂăĄąĆćĈĉĊċČčĎďĐđĒēĔĕĖėĘęĚěĜĝĞğĠġĤĥħĨĩĪīĬĭĮįıĲĳĴĵĹĺĽľĿŀŁłŃńŇňŊŋŌōŎŏŐőŒœŔŕŗŘřŚśŜŝŞşŠšŤťŨũŪūŬŭŮůŰűŲųŴŵŶŷŸŹźŻżŽžˆˇ’ﬁﬂ"


def schoon(tekst):
    """Alleen tekens die de fonts kennen; spaties samenvoegen; hooguit MAX_NAAM tekens."""
    tekst = "".join(c if (c in TEKENS or c == " ") else "" for c in (tekst or ""))
    tekst = " ".join(tekst.split())
    return tekst[:MAX_NAAM].strip()


def font(bestand):
    pad = paden.FONTS / bestand
    for f in bpy.data.fonts:
        if f.filepath and bpy.path.abspath(f.filepath) == str(pad):
            return f
    return bpy.data.fonts.load(str(pad), check_existing=True)


def tekst_object(scene, naam, objnaam, fontbestand, *, extrude=0.1, bevel=0.0, bevel_resolutie=2,
                 resolutie=6, spatiering=1.0):
    """Een tekstobject (FONT) in de XY-vlakte, gecentreerd. Nog niet rechtop."""
    data = bpy.data.curves.new(objnaam, 'FONT')
    data.body = naam
    data.font = font(fontbestand)
    data.extrude = extrude
    data.bevel_depth = bevel
    data.bevel_resolution = bevel_resolutie
    data.resolution_u = resolutie
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.space_character = spatiering
    obj = bpy.data.objects.new(objnaam, data)
    scene.collection.objects.link(obj)
    return obj


def _evalueer(scene, obj):
    dg = scene.view_layers[0].depsgraph
    dg.update()
    return obj.evaluated_get(dg)


def _naar_mesh(scene, obj, naam):
    """Tekst naar mesh. Voorkant, achterkant en zijkanten komen los uit Blender; aan elkaar lassen
    (Merge by Distance), anders is een letter geen gesloten vorm."""
    import bmesh
    me = bpy.data.meshes.new_from_object(_evalueer(scene, obj), preserve_all_data_layers=False)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    # Alle vlakken naar buiten (consistente normalen).
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return me


def _maten(me):
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    return (Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))))


def naam_mesh(scene, naam, objnaam, fontbestand, *, breedte=4.0, hoogte=1.5, extrude=0.1, bevel=0.0,
              remesh=False, doel_vertices=6000, spatiering=1.0):
    """Mesh-object van de naam: rechtop (leesbaar vanaf -Y), midden op de oorsprong.

    `breedte`/`hoogte` zijn de grootste maten in Blender-eenheden. Met `remesh` krijgt de mesh een
    gelijkmatig, gesloten net (Voxel Remesh): nodig voor Cloth met Pressure, anders blaast een lange
    letter anders op dan een korte.
    """
    tekst = tekst_object(scene, naam, objnaam + " (tekst)", fontbestand, extrude=extrude, bevel=bevel,
                         spatiering=spatiering)
    me = _naar_mesh(scene, tekst, objnaam)
    bpy.data.objects.remove(tekst)
    if not me.vertices:  # bijv. alleen leestekens die toch niets tekenen
        bpy.data.meshes.remove(me)
        tekst = tekst_object(scene, "?", objnaam + " (tekst)", fontbestand, extrude=extrude, bevel=bevel)
        me = _naar_mesh(scene, tekst, objnaam)
        bpy.data.objects.remove(tekst)

    laag, hoog = _maten(me)
    maat = hoog - laag
    schaal = min(breedte / max(maat.x, 1e-6), hoogte / max(maat.y, 1e-6))
    midden = (laag + hoog) / 2
    me.transform(Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Scale(schaal, 4) @ Matrix.Translation(-midden))

    if remesh:
        letterhoogte = maat.y * schaal
        voxel = 0.04 * letterhoogte
        for _ in range(6):
            nieuw = _remesh_per_eiland(scene, me, voxel, objnaam)
            if len(nieuw.vertices) <= doel_vertices * 1.25 or voxel > 0.2 * letterhoogte:
                bpy.data.meshes.remove(me)
                me = nieuw
                break
            aantal = len(nieuw.vertices)
            bpy.data.meshes.remove(nieuw)
            voxel *= math.sqrt(aantal / doel_vertices)

    me.name = objnaam
    me.shade_smooth()
    obj = bpy.data.objects.new(objnaam, me)
    scene.collection.objects.link(obj)
    return obj


def _eilanden(me):
    """Losse delen van de mesh (een letter, de puntjes op de ë): lijsten met vlak-indices."""
    ouder = list(range(len(me.vertices)))

    def wortel(i):
        while ouder[i] != i:
            ouder[i] = ouder[ouder[i]]
            i = ouder[i]
        return i

    for e in me.edges:
        a, b = wortel(e.vertices[0]), wortel(e.vertices[1])
        if a != b:
            ouder[a] = b
    groepen = {}
    for p in me.polygons:
        groepen.setdefault(wortel(p.vertices[0]), []).append(p.index)
    return list(groepen.values())


def _remesh_per_eiland(scene, me, voxel, objnaam):
    """Voxel Remesh per letter. Eén Remesh over de hele naam plakt letters en puntjes die dicht bij
    elkaar staan aan elkaar (gemeten: de ë van Daniël werd één klont)."""
    import bmesh
    totaal = bmesh.new()
    for vlakken in _eilanden(me):
        index = {}
        verts, faces = [], []
        for pi in vlakken:
            f = []
            for vi in me.polygons[pi].vertices:
                if vi not in index:
                    index[vi] = len(verts)
                    verts.append(me.vertices[vi].co.copy())
                f.append(index[vi])
            faces.append(f)
        deel = bpy.data.meshes.new(objnaam + " (deel)")
        deel.from_pydata(verts, [], faces)
        hulp = bpy.data.objects.new(objnaam + " (remesh)", deel)
        scene.collection.objects.link(hulp)
        mod = hulp.modifiers.new("Remesh", 'REMESH')
        mod.mode = 'VOXEL'
        mod.voxel_size = voxel
        klaar = bpy.data.meshes.new_from_object(_evalueer(scene, hulp))
        bpy.data.objects.remove(hulp)
        bpy.data.meshes.remove(deel)
        totaal.from_mesh(klaar)
        bpy.data.meshes.remove(klaar)
    uit = bpy.data.meshes.new(objnaam)
    totaal.to_mesh(uit)
    totaal.free()
    return uit
