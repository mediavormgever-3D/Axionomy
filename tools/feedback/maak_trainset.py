# SPDX-License-Identifier: GPL-3.0-or-later
"""Trainset voor een eigen beslislaagje: renders met willekeurige variatie, de antwoorden volgen uit de bouw.

    app\\blender\\blender.exe -b --factory-startup --python tools\\feedback\\maak_trainset.py -- <doelmap> [factor]

Blender maakt dus zelf de voorbeelden en weet per render wat er staat. `None` betekent: de vraag telt
hier niet mee, omdat ook een mens er geen eenduidig antwoord op zou geven.
"""

import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
DOEL = Path(ARGS[0])
DOEL.mkdir(parents=True, exist_ok=True)
FACTOR = float(ARGS[1]) if len(ARGS) > 1 else 1.0
AANTAL = {"robot": 240, "sneeuw": 120, "materiaal": 120, "huis": 150, "sfeer": 100, "textuur": 100, "schip": 100}
random.seed(4242)
GRIJS = (0.8, 0.8, 0.8)
PLAATJES = Path(__file__).resolve().parents[2] / "lessen"


def r(a, b):
    return random.uniform(a, b)


def leeg():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for b in list(coll):
            if b.users == 0:
                coll.remove(b)
    w = bpy.context.scene.world or bpy.data.worlds.new("Wereld")
    bpy.context.scene.world = w
    w.use_nodes = True
    achter = w.node_tree.nodes["Background"]
    g = r(0.2, 0.45)
    achter.inputs[0].default_value = (g, g * r(0.95, 1.1), g * r(1.0, 1.25), 1)
    achter.inputs[1].default_value = r(0.4, 0.8)


def mat(kleur=GRIJS, metallic=0.0, roughness=0.5, emissie=0.0):
    m = bpy.data.materials.new("M")
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kleur, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    if emissie:
        b.inputs["Emission Color"].default_value = (*kleur, 1)
        b.inputs["Emission Strength"].default_value = emissie
    return m


def fel_kleur():
    k = [r(0.03, 0.35), r(0.03, 0.35), r(0.03, 0.35)]
    k[random.randrange(3)] = r(0.6, 1.0)
    if random.random() < 0.4:
        k[random.randrange(3)] = r(0.5, 0.95)
    return tuple(k)


def vorm(soort, plek, schaal=(1, 1, 1), materiaal=None, rot=(0, 0, 0)):
    ops = {"kubus": bpy.ops.mesh.primitive_cube_add, "bol": bpy.ops.mesh.primitive_uv_sphere_add,
           "cilinder": bpy.ops.mesh.primitive_cylinder_add, "kegel": bpy.ops.mesh.primitive_cone_add}
    ops[soort](location=plek, rotation=[math.radians(g) for g in rot])
    o = bpy.context.active_object
    o.scale = schaal
    if soort in ("bol", "cilinder", "kegel"):
        bpy.ops.object.shade_smooth()
    if materiaal is not None:
        o.data.materials.append(materiaal)
    return o


def vloer(m=None):
    g = r(0.2, 0.5)
    return vorm("kubus", (0, 0, -0.05), (r(6, 9), r(6, 9), 0.05), m or mat((g, g, g * r(0.95, 1.15))))


def lamp(soort='SUN', energie=3.0, kleur=(1, 1, 1), plek=(4, -4, 8), rot=(40, 10, 30)):
    d = bpy.data.lights.new("L", soort)
    d.energy, d.color = energie, kleur
    o = bpy.data.objects.new("L", d)
    o.location = plek
    o.rotation_euler = [math.radians(g) for g in rot]
    bpy.context.scene.collection.objects.link(o)


def gewoon_licht():
    lamp(energie=r(2.2, 4.0), rot=(r(25, 55), r(-5, 20), r(10, 60)))


def beeld(naam):
    m = mat()
    pad = next(PLAATJES.glob(f"*/textures/{naam}.png"))
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(pad), check_existing=True)
    m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


# --- bouwstenen -------------------------------------------------------------------------------

def bouw_robot(hoofd=True, lijf=True, armen=True, benen=True, los=False, kleur=True):
    romp = mat(fel_kleur(), random.choice((0, 0.7)), r(0.2, 0.6)) if kleur else None
    kop = mat(fel_kleur(), 0, r(0.2, 0.6)) if kleur else None
    breed, hoog = r(0.75, 1.2), r(0.85, 1.3)
    z = 1.1 + hoog
    gat = r(0.7, 1.6) if los else 0
    if lijf:
        vorm(random.choice(("kubus", "cilinder")), (0, 0, z), (breed, r(0.5, 0.8), hoog), romp)
    if hoofd:
        s = r(0.45, 0.7)
        vorm(random.choice(("kubus", "bol", "cilinder")), (0, 0, z + hoog + s + gat), (s, s, s), kop)
        if kleur and random.random() < 0.5:
            vorm("cilinder", (0, 0, z + hoog + 2 * s + gat + 0.3), (0.04, 0.04, 0.3), kop)
        if kleur and random.random() < 0.5:
            oog = mat((1, r(0, 0.3), 0.03), emissie=3)
            vorm("bol", (-s * 0.4, -s * 0.95, z + hoog + s * 1.1 + gat), (0.12, 0.07, 0.12), oog)
            vorm("bol", (s * 0.4, -s * 0.95, z + hoog + s * 1.1 + gat), (0.12, 0.07, 0.12), oog)
    if armen:
        d = r(0.18, 0.28)
        f = random.choice(("cilinder", "kubus"))
        for x in (-1, 1):
            vorm(f, (x * (breed + d + gat), 0, z + r(-0.1, 0.2)), (d, d, hoog * r(0.7, 0.95)), romp)
    if benen:
        d = r(0.22, 0.34)
        f = random.choice(("cilinder", "kubus"))
        for x in (-1, 1):
            vorm(f, (x * breed * 0.5, 0, 0.55 - min(gat, 0)), (d, d, 0.55), romp)
        if los:
            bpy.context.active_object.location.x += x * gat


def bouw_sneeuw(aantal=3, neus=True, hoed=True, naast=False):
    wit = mat((r(0.85, 0.98), r(0.88, 0.98), r(0.9, 1.0)), roughness=r(0.5, 0.9))
    z, s, x = 0, r(0.9, 1.15), 0
    top = 0
    for i in range(aantal):
        if naast:
            vorm("bol", (x, 0, s), (s, s, s), wit)
            x += 2.4 * s
        else:
            vorm("bol", (0, 0, z + s), (s, s, s), wit)
        top, kop = z + 2 * s, s
        z = top - 0.2 * s
        s *= r(0.65, 0.8)
    if neus:
        h = top - kop
        vorm("kegel", (0, -kop - 0.2, h), (0.09, 0.09, 0.3), mat((1, r(0.25, 0.5), 0.03)), rot=(90, 0, 0))
    if hoed:
        k = random.choice(((0.02, 0.02, 0.02), fel_kleur()))
        vorm("cilinder", (0, 0, top + 0.3), (kop * 0.75, kop * 0.75, 0.32), mat(k))


def bouw_huis(muren=True, dak=True, deur=True, ramen=True):
    bx, by, h = r(1.8, 2.6), r(1.5, 2.2), r(1.2, 1.8)
    if muren:
        vorm("kubus", (0, 0, h), (bx, by, h), mat(random.choice(((0.65, 0.3, 0.2), (0.8, 0.75, 0.6), fel_kleur()))))
    if dak:
        vorm("kegel", (0, 0, 2 * h + r(0.8, 1.1)), (bx * 1.4, bx * 1.4, r(0.8, 1.1)), mat((r(0.15, 0.45), r(0.05, 0.2), r(0.03, 0.15))), rot=(0, 0, 45))
    if deur:
        vorm("kubus", (r(-0.5, 0.5), -by - 0.03, 0.85), (0.42, 0.04, 0.85), mat(random.choice(((0.3, 0.15, 0.06), fel_kleur()))))
    if ramen:
        glas = mat((r(0.4, 0.7), r(0.65, 0.85), 1), emissie=random.choice((0, 1)))
        for x in random.sample((-1.3, -0.65, 0.65, 1.3), random.randint(1, 3)):
            vorm("kubus", (x * bx / 2.2, -by - 0.03, h * 1.2), (0.34, 0.04, 0.34), glas)
        if random.random() < 0.4:
            vorm("kubus", (bx + 0.03, 0, h * 1.2), (0.04, 0.34, 0.34), glas)


def bouw_schip(romp=True, neus=True, vinnen=True, licht=True):
    d, h = r(0.6, 0.95), r(1.6, 2.4)
    z = h + 0.4
    if romp:
        vorm(random.choice(("cilinder", "cilinder", "bol")), (0, 0, z), (d, d, h), mat(random.choice(((0.8, 0.82, 0.85), fel_kleur())), r(0.3, 1.0), r(0.15, 0.5)))
    if neus:
        vorm("kegel", (0, 0, z + h + d), (d, d, d), mat(fel_kleur()))
    if vinnen:
        v = mat(fel_kleur())
        for x, y in random.sample(((1, 0), (-1, 0), (0, 1), (0, -1)), random.randint(3, 4)):
            vorm("kubus", (x * (d + 0.4), y * (d + 0.4), 0.9), (0.42 if x else 0.08, 0.42 if y else 0.08, r(0.5, 0.8)), v)
    if licht:
        if random.random() < 0.6:
            vorm("bol", (0, -d, z + h * 0.4), (0.3, 0.12, 0.3), mat((0.2, r(0.5, 0.8), 1), emissie=r(1.5, 4)))
        else:
            vorm("kegel", (0, 0, 0.1), (0.5, 0.5, 0.5), mat((1, r(0.3, 0.6), 0.05), emissie=r(3, 7)), rot=(180, 0, 0))


def ander(behalve):
    keuze = random.choice([k for k in ("robot", "sneeuw", "huis", "schip") if k != behalve])
    {"robot": bouw_robot, "sneeuw": bouw_sneeuw, "huis": bouw_huis, "schip": bouw_schip}[keuze]()
    return keuze


# --- de opdrachten: elke functie bouwt en geeft de antwoorden in de volgorde van vragen.json ---

def maak_robot():
    vloer()
    gewoon_licht()
    t = random.choices(("heel", "grijs", "los", "geen_armen", "geen_benen", "alleen_romp", "geen_hoofd", "kubus", "leeg", "ander"), (25, 12, 15, 10, 8, 10, 5, 5, 5, 5))[0]
    if t == "kubus":
        vorm("kubus", (0, 0, 1), (1, 1, 1))
        return t, [0, None, 0, 0, None, 0, 0]
    if t == "leeg":
        return t, [0, 0, 0, 0, None, None, 0]
    if t == "ander":
        k = ander("robot")
        return t, [None if k == "sneeuw" else 0, None if k == "sneeuw" else 0, 0, 0, None, None, 0]
    p = dict(hoofd=t != "geen_hoofd", armen=t not in ("geen_armen", "alleen_romp"), benen=t not in ("geen_benen", "alleen_romp"), los=t == "los", kleur=t != "grijs")
    bouw_robot(**p)
    heel = p["hoofd"] and p["armen"] and p["benen"]
    return t, [int(p["hoofd"]), 1, int(p["armen"]), int(p["benen"]), 0 if p["los"] else 1, int(p["kleur"]), 1 if heel else None]


def maak_sneeuw():
    vloer()
    gewoon_licht()
    t = random.choices(("heel", "kaal", "neus", "hoed", "twee", "een", "naast", "ander"), (30, 15, 10, 10, 15, 5, 5, 10))[0]
    if t == "ander":
        ander("sneeuw")
        return t, [0, 0, 0, 0]
    aantal = {"twee": 2, "een": 1}.get(t, 3)
    neus, hoed = t in ("heel", "neus"), t in ("heel", "hoed")
    bouw_sneeuw(aantal, neus, hoed, t == "naast")
    stapel = aantal == 3 and t != "naast"
    lijkt = 1 if stapel and (neus or hoed) else 0 if t in ("een", "naast") else None
    return t, [int(stapel), int(neus), int(hoed), lijkt]


def maak_materiaal():
    vloer()
    gewoon_licht()
    def stijl(s):
        return {"goud": lambda: mat((1.0, r(0.65, 0.8), r(0.15, 0.35)), 1.0, r(0.1, 0.3)),
                "plastic": lambda: mat(fel_kleur(), 0.0, r(0.05, 0.18)),
                "rubber": lambda: mat((r(0.02, 0.1), r(0.02, 0.1), r(0.02, 0.1)), 0.0, r(0.85, 1.0)),
                "gewoon": lambda: mat(fel_kleur(), 0.0, 0.5),
                "grijs": lambda: mat(GRIJS, 0.0, 0.5)}[s]()
    t = random.choices(("alle", "grijs", "gewoon", "mix"), (35, 15, 20, 30))[0]
    if t == "alle":
        stijlen = random.sample(("goud", "plastic", "rubber"), 3)
    elif t in ("grijs", "gewoon"):
        stijlen = [t] * 3
    else:
        stijlen = random.choices(("goud", "plastic", "rubber", "gewoon", "grijs"), k=3)
    x = r(2.6, 3.4)
    for s, px in zip(stijlen, (-x, 0, x)):
        vorm("bol", (px, r(-0.5, 0.5), 1), (1, 1, 1), stijl(s))
    return t, [int("goud" in stijlen), int("plastic" in stijlen), int("rubber" in stijlen), int(all(s == "grijs" for s in stijlen))]


def maak_huis():
    vloer()
    gewoon_licht()
    t = random.choices(("heel", "geen_deur", "geen_ramen", "kaal", "muren", "dak", "zonder_dak", "ander"), (30, 10, 10, 15, 8, 5, 7, 15))[0]
    if t == "ander":
        ander("huis")
        return t, [0, 0, 0, 0, 0]
    p = dict(muren=t != "dak", dak=t not in ("muren", "zonder_dak"), deur=t in ("heel", "geen_ramen", "zonder_dak"), ramen=t in ("heel", "geen_deur", "zonder_dak"))
    bouw_huis(**p)
    lijkt = 1 if p["muren"] and p["dak"] else None
    return t, [int(p["muren"]), int(p["dak"]), int(p["deur"]), int(p["ramen"]), lijkt]


def warm_kleur():
    return (1, r(0.35, 0.6), r(0.08, 0.25))


def maak_sfeer():
    vloer()
    random.choice((bouw_huis, bouw_huis, bouw_huis, bouw_robot, bouw_sneeuw))()
    t = random.choices(("warm_donker", "wit_fel", "warm_fel", "koel_donker"), (40, 30, 15, 15))[0]
    if t == "warm_donker":
        lamp(energie=r(0.5, 1.5), kleur=warm_kleur(), rot=(r(65, 85), 0, r(30, 80)))
        if random.random() < 0.7:
            lamp('POINT', r(60, 180), warm_kleur(), (r(1.5, 3.5), r(-4, -2), r(2, 4)))
    elif t == "wit_fel":
        lamp(energie=r(3, 8))
    elif t == "warm_fel":
        lamp(energie=r(5, 9), kleur=warm_kleur())
    else:
        lamp(energie=r(0.4, 1.2), kleur=(r(0.3, 0.5), r(0.5, 0.7), 1), rot=(r(60, 85), 0, r(30, 80)))
    return t, [int("warm" in t), int("donker" in t)]


def maak_textuur():
    gewoon_licht()
    t = random.choices(("beide", "geen", "kist", "vloer"), (40, 20, 20, 20))[0]
    hout = random.random() < 0.3
    vloer(beeld("tegels") if t in ("beide", "vloer") else None)
    k = beeld("hout") if t in ("beide", "kist") else mat((0.4, 0.25, 0.1) if hout else random.choice((GRIJS, fel_kleur())))
    s = r(0.8, 1.2)
    vorm("kubus", (r(-0.5, 0.5), r(-0.5, 0.5), s), (s, s, s), k, rot=(0, 0, r(-30, 30)))
    return t, [int(t in ("beide", "kist")), int(t in ("beide", "vloer"))]


def maak_schip():
    vloer()
    gewoon_licht()
    t = random.choices(("heel", "geen_vinnen", "geen_licht", "geen_neus", "romp", "ander"), (40, 12, 12, 8, 8, 20))[0]
    if t == "ander":
        ander("schip")
        return t, [0, 0, 0, 0, 0]
    p = dict(neus=t not in ("geen_neus", "romp"), vinnen=t not in ("geen_vinnen", "romp"), licht=t not in ("geen_licht", "romp"))
    bouw_schip(**p)
    return t, [1, int(p["neus"]), int(p["vinnen"]), int(p["licht"]), 1 if t in ("heel", "geen_vinnen", "geen_licht") else None]


def render(pad):
    s = bpy.context.scene
    d = bpy.data.cameras.new("Camera")
    d.lens = r(40, 52)
    c = bpy.data.objects.new("Camera", d)
    s.collection.objects.link(c)
    hoek, afstand = math.radians(r(-75, -25)), r(13, 17)
    c.location = Vector((afstand * math.cos(hoek), afstand * math.sin(hoek), r(5, 10)))
    c.rotation_euler = (Vector((0, 0, r(1.8, 3.0))) - c.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera = c
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y = 720, 540
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    s.render.filepath = str(pad)
    bpy.ops.render.render(write_still=True)


MAKERS = {"robot": maak_robot, "sneeuw": maak_sneeuw, "materiaal": maak_materiaal, "huis": maak_huis, "sfeer": maak_sfeer, "textuur": maak_textuur, "schip": maak_schip}
uit = []
for soort, aantal in AANTAL.items():
    for i in range(round(aantal * FACTOR)):
        leeg()
        toestand, waar = MAKERS[soort]()
        naam = f"{soort}-{i:04}.png"
        render(DOEL / naam)
        uit.append({"id": naam[:-4], "soort": soort, "toestand": toestand, "waar": waar, "render": naam})
    print("GEMAAKT", soort, aantal, flush=True)
    (DOEL / "trainset.json").write_text(json.dumps(uit, ensure_ascii=False, indent=0), encoding="utf-8")
print("KLAAR", len(uit), flush=True)
