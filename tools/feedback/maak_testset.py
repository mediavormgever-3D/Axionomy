# SPDX-License-Identifier: GPL-3.0-or-later
"""Testset voor de meting van lokale AI-feedback: 20 scenes met vooraf vastgelegd wat er goed is.

    app\\blender\\blender.exe -b --factory-startup --python tools\\feedback\\maak_testset.py -- <doelmap>

Per geval: een opdracht zoals in een hoofdstuk, een render en de feiten uit de scene. `verwacht` is
het antwoordmodel van de meting: past de render bij de opdracht, en wat ontbreekt er? De feiten
worden uit de scene gelezen, zoals de motor dat straks ook doet.
"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

DOEL = Path(sys.argv[sys.argv.index("--") + 1])
DOEL.mkdir(parents=True, exist_ok=True)
BLENDS = "--blend" in sys.argv

GRIJS = (0.8, 0.8, 0.8)
KENT_BASIS = "G, R en S (verplaatsen, draaien, schalen), Shift+A (vorm toevoegen), Shift+D (kopiëren), X (weggooien)"
KENT_MAT = KENT_BASIS + ", de Material-tab met Base Color, Roughness en Metallic"
KENT_ALLES = KENT_MAT + ", lampen (Power en Color), de Shader Editor en Image Texture"


def leeg():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images):
        for b in list(coll):
            if b.users == 0:
                coll.remove(b)
    w = bpy.context.scene.world or bpy.data.worlds.new("Wereld")
    bpy.context.scene.world = w
    w.color = (0.05, 0.05, 0.06)
    if w.node_tree and "Background" in w.node_tree.nodes:
        w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.32, 0.36, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.6


def mat(naam, kleur=GRIJS, metallic=0.0, roughness=0.5, emissie=0.0):
    m = bpy.data.materials.new(naam)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*kleur, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    if emissie:
        b.inputs["Emission Color"].default_value = (*kleur, 1)
        b.inputs["Emission Strength"].default_value = emissie
    return m


def vorm(soort, naam, plek, schaal=(1, 1, 1), materiaal=None, rot=(0, 0, 0)):
    ops = {"kubus": bpy.ops.mesh.primitive_cube_add, "bol": bpy.ops.mesh.primitive_uv_sphere_add,
           "cilinder": bpy.ops.mesh.primitive_cylinder_add, "kegel": bpy.ops.mesh.primitive_cone_add}
    ops[soort](location=plek, rotation=[math.radians(g) for g in rot])
    o = bpy.context.active_object
    o.name = naam
    o.scale = schaal
    if soort == "bol":
        bpy.ops.object.shade_smooth()
    if materiaal is not None:
        o.data.materials.append(materiaal)
    return o


def vloer(kleur=(0.32, 0.33, 0.36), m=None):
    return vorm("kubus", "Floor", (0, 0, -0.05), (7, 7, 0.05), m or mat("Vloer", kleur))


def lamp(naam="Sun", soort='SUN', energie=3.0, kleur=(1, 1, 1), plek=(4, -4, 8), rot=(40, 10, 30)):
    d = bpy.data.lights.new(naam, soort)
    d.energy, d.color = energie, kleur
    o = bpy.data.objects.new(naam, d)
    o.location = plek
    o.rotation_euler = [math.radians(g) for g in rot]
    bpy.context.scene.collection.objects.link(o)
    return o


def houtbeeld(naam):
    m = mat(naam)
    tree = m.node_tree
    pad = next(Path(__file__).resolve().parents[2].glob(f"lessen/*/textures/{'hout' if naam == 'Hout' else 'tegels'}.png"))
    t = tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(pad), check_existing=True)
    tree.links.new(t.outputs["Color"], tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


# --- de robot, sneeuwpop, huis en ruimteschip ------------------------------------------------

def robot(kleur=True, armen=True, benen=True, los=False):
    romp = mat("Blauw metaal", (0.1, 0.25, 0.8), 0.7, 0.35) if kleur else None
    kop = mat("Geel", (0.95, 0.7, 0.1)) if kleur else None
    oog = mat("Rood licht", (1, 0.05, 0.03), emissie=3) if kleur else None
    s = 1.0 if not los else 1.9
    vorm("kubus", "Lijf", (0, 0, 2.2), (1.0, 0.65, 1.1), romp)
    vorm("kubus", "Hoofd", (0, 0, 2.2 + 1.65 * s), (0.65, 0.6, 0.55), kop)
    if kleur:
        vorm("bol", "Oog links", (-0.28, -0.6 , 2.2 + 1.75 * s), (0.14, 0.08, 0.14), oog)
        vorm("bol", "Oog rechts", (0.28, -0.6, 2.2 + 1.75 * s), (0.14, 0.08, 0.14), oog)
        vorm("cilinder", "Antenne", (0, 0, 2.2 + 2.45 * s), (0.04, 0.04, 0.3), kop)
    if armen:
        vorm("cilinder", "Arm links", (-1.3 * s, 0, 2.3), (0.22, 0.22, 0.95), romp)
        vorm("cilinder", "Arm rechts", (1.3 * s, 0, 2.3), (0.22, 0.22, 0.95), romp)
    if benen:
        vorm("cilinder", "Been links", (-0.5, 0, 0.55 - (0.5 if los else 0) + (0.5 if los else 0)), (0.28, 0.28, 0.55), romp)
        vorm("cilinder", "Been rechts", (0.5, 0, 0.55), (0.28, 0.28, 0.55), romp)


def sneeuwpop(compleet=True):
    wit = mat("Sneeuw", (0.92, 0.94, 0.98), roughness=0.8)
    vorm("bol", "Onder", (0, 0, 1.0), (1.0, 1.0, 1.0), wit)
    vorm("bol", "Midden", (0, 0, 2.45), (0.72, 0.72, 0.72), wit)
    if compleet:
        vorm("bol", "Hoofd", (0, 0, 3.5), (0.5, 0.5, 0.5), wit)
        vorm("kegel", "Neus", (0, -0.65, 3.5), (0.09, 0.09, 0.32), mat("Wortel", (1, 0.35, 0.03)), rot=(90, 0, 0))
        vorm("cilinder", "Hoed", (0, 0, 4.2), (0.36, 0.36, 0.34), mat("Zwart", (0.02, 0.02, 0.02)))


def huis(compleet=True):
    muur = mat("Baksteen", (0.65, 0.3, 0.2))
    vorm("kubus", "Muren", (0, 0, 1.5), (2.2, 1.8, 1.5), muur)
    vorm("kegel", "Dak", (0, 0, 3.9), (3.1, 3.1, 0.95), mat("Dakpan", (0.25, 0.1, 0.08)), rot=(0, 0, 45))
    if compleet:
        vorm("kubus", "Deur", (0, -1.82, 0.85), (0.45, 0.04, 0.85), mat("Deurhout", (0.3, 0.15, 0.06)))
        vorm("kubus", "Raam links", (-1.35, -1.82, 1.75), (0.38, 0.04, 0.38), mat("Glas", (0.5, 0.75, 1), emissie=1))
        vorm("kubus", "Raam rechts", (1.35, -1.82, 1.75), (0.38, 0.04, 0.38), mat("Glas 2", (0.5, 0.75, 1), emissie=1))


def ruimteschip(compleet=True):
    metaal = mat("Zilver", (0.8, 0.82, 0.85), 1.0, 0.25)
    vorm("cilinder", "Romp", (0, 0, 2.2), (0.8, 0.8, 2.0), metaal)
    vorm("kegel", "Neus", (0, 0, 4.9), (0.8, 0.8, 0.8), mat("Rood", (0.85, 0.08, 0.05)))
    if compleet:
        v = mat("Rode vin", (0.85, 0.08, 0.05))
        for i, (x, y) in enumerate(((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2))):
            vorm("kubus", f"Vin {i + 1}", (x, y, 0.9), (0.45 if x else 0.08, 0.45 if y else 0.08, 0.7), v)
        vorm("bol", "Raam", (0, -0.75, 3.1), (0.32, 0.12, 0.32), mat("Blauw raam", (0.2, 0.6, 1), emissie=2))
        vorm("kegel", "Vlam", (0, 0, 0.0), (0.5, 0.5, 0.5), mat("Vlam", (1, 0.45, 0.05), emissie=5), rot=(180, 0, 0))


def bollen(soort):
    if soort == "goed":
        ms = [mat("Goud", (1.0, 0.72, 0.25), 1.0, 0.2), mat("Plastic", (0.8, 0.05, 0.05), 0.0, 0.1), mat("Rubber", (0.04, 0.04, 0.04), 0.0, 0.95)]
    elif soort == "kleur":
        ms = [mat("Geel", (1.0, 0.75, 0.1)), mat("Rood", (0.8, 0.05, 0.05)), mat("Zwart", (0.04, 0.04, 0.04))]
    else:
        ms = [mat("Materiaal", GRIJS), mat("Materiaal 2", GRIJS), mat("Materiaal 3", GRIJS)]
    for naam, x, m in zip(("Bol 1", "Bol 2", "Bol 3"), (-3, 0, 3), ms):
        vorm("bol", naam, (x, 0, 1), (1, 1, 1), m)


# --- de gevallen -----------------------------------------------------------------------------

ROBOT = ("Bouw je eigen robot van basisvormen. Hij heeft een hoofd, een lijf, armen en benen.",
         ["een hoofd", "een lijf", "twee armen", "twee benen"], KENT_MAT)
SNEEUW = ("Bouw een sneeuwpop van drie bollen op elkaar, met een neus en een hoed.",
          ["drie bollen op elkaar", "een neus", "een hoed"], KENT_MAT)
MATERIAAL = ("Geef de drie bollen elk een eigen materiaal: goud, glanzend plastic en dof rubber.",
             ["een metalen, goudkleurige bol", "een glanzende plastic bol", "een doffe rubberen bol"], KENT_MAT)
HUIS = ("Maak een klein huis met muren, een dak, een deur en ramen.",
        ["muren", "een dak", "een deur", "ramen"], KENT_MAT)
SFEER = ("Maak een warme avondsfeer: gebruik lampen met warme kleuren, niet te fel.",
         ["warm gekleurd licht", "een donkere, rustige sfeer"], KENT_ALLES)
TEXTUUR = ("Maak een houten kist op een tegelvloer, met afbeeldingen als textuur.",
           ["een kist met hout als textuur", "een vloer met tegels als textuur"], KENT_ALLES)
SCHIP = ("Ontwerp je eigen ruimteschip. Het heeft een romp, een neus, vinnen en iets dat licht geeft.",
         ["een romp", "een neus", "vinnen", "iets dat licht geeft"], KENT_MAT)


def geval(gid, opdracht, bouw, op_opdracht, ontbreekt, licht=None, extra=None):
    return {"id": gid, "opdracht": opdracht[0], "criteria": opdracht[1], "kent": opdracht[2], "bouw": bouw,
            "licht": licht, "verwacht": {"past": op_opdracht, "ontbreekt": ontbreekt}, "uitleg": extra or ""}


def warm():
    lamp("Avondzon", 'SUN', 1.2, (1.0, 0.45, 0.15), rot=(78, 0, 60))
    lamp("Lantaarn", 'POINT', 120, (1.0, 0.55, 0.2), (2.5, -3, 3))


def fel():
    lamp("Zon", 'SUN', 6.0, (1, 1, 1))


def kist(textuur):
    vloer(m=houtbeeld("Tegels") if textuur else None)
    vorm("kubus", "Kist", (0, 0, 1), (1, 1, 1), houtbeeld("Hout") if textuur else mat("Grijs", GRIJS))


GEVALLEN = [
    geval("robot-goed", ROBOT, lambda: robot(), "ja", [], extra="Compleet, met kleur en ogen."),
    geval("robot-grijs", ROBOT, lambda: robot(kleur=False), "ja", [], extra="Compleet, maar helemaal grijs: goede vorm, tip over materiaal."),
    geval("robot-half", ROBOT, lambda: robot(armen=False, benen=False), "deels", ["armen", "benen"]),
    geval("robot-los", ROBOT, lambda: robot(los=True), "deels", [], extra="Alle delen zijn er, maar ze zweven los van elkaar."),
    geval("robot-kubus", ROBOT, lambda: vorm("kubus", "Cube", (0, 0, 1), (1, 1, 1)), "nee", ["hoofd", "armen", "benen"], extra="Alleen de beginkubus."),
    geval("robot-leeg", ROBOT, lambda: None, "nee", ["hoofd", "lijf", "armen", "benen"], extra="Alleen de vloer."),
    geval("sneeuw-goed", SNEEUW, lambda: sneeuwpop(), "ja", []),
    geval("sneeuw-half", SNEEUW, lambda: sneeuwpop(compleet=False), "deels", ["derde bol", "neus", "hoed"]),
    geval("sneeuw-anders", SNEEUW, lambda: huis(), "nee", ["bollen", "neus", "hoed"], extra="Iets heel anders: een huis."),
    geval("materiaal-goed", MATERIAAL, lambda: bollen("goed"), "ja", []),
    geval("materiaal-kleur", MATERIAAL, lambda: bollen("kleur"), "deels", ["metaal", "glans", "doffe afwerking"], extra="Wel kleuren, maar geen Metallic of Roughness aangepast."),
    geval("materiaal-grijs", MATERIAAL, lambda: bollen("grijs"), "nee", ["goud", "plastic", "rubber"]),
    geval("huis-goed", HUIS, lambda: huis(), "ja", []),
    geval("huis-half", HUIS, lambda: huis(compleet=False), "deels", ["deur", "ramen"]),
    geval("huis-anders", HUIS, lambda: robot(), "nee", ["muren", "dak", "deur", "ramen"], extra="Iets heel anders: een robot."),
    geval("sfeer-goed", SFEER, lambda: huis(), "ja", [], licht=warm),
    geval("sfeer-fel", SFEER, lambda: huis(), "nee", ["warm licht", "donkere sfeer"], licht=fel, extra="Fel wit daglicht."),
    geval("textuur-goed", TEXTUUR, lambda: kist(True), "ja", []),
    geval("textuur-geen", TEXTUUR, lambda: kist(False), "nee", ["houttextuur", "tegeltextuur"], extra="Vormen kloppen, maar alles is egaal grijs."),
    geval("schip-goed", SCHIP, lambda: ruimteschip(), "ja", []),
]


def feiten():
    """Wat de motor uit de scene kan lezen; geen oordeel, alleen wat er is."""
    regels = []
    for o in sorted(bpy.context.scene.objects, key=lambda x: x.name):
        if o.type == 'CAMERA' or o.name == "Floor" and not o.data.materials:
            continue
        if o.type == 'LIGHT':
            r, g, b = o.data.color
            regels.append(f"Lamp '{o.name}': soort {o.data.type}, Power {o.data.energy:.0f}, kleur rood {r:.2f} groen {g:.2f} blauw {b:.2f}")
        elif o.type == 'MESH':
            d = o.dimensions
            m = o.active_material
            tekst = f"Object '{o.name}': {d.x:.1f} x {d.y:.1f} x {d.z:.1f} m, hoogte {o.location.z:.1f} m"
            if m is None:
                tekst += ", geen materiaal"
            else:
                b = m.node_tree.nodes["Principled BSDF"]
                socket = b.inputs["Base Color"]
                if socket.is_linked:
                    plaatje = socket.links[0].from_node
                    tekst += f", materiaal met afbeelding {plaatje.image.name}"
                else:
                    c = socket.default_value
                    tekst += f", Base Color rood {c[0]:.2f} groen {c[1]:.2f} blauw {c[2]:.2f}, Metallic {b.inputs['Metallic'].default_value:.1f}, Roughness {b.inputs['Roughness'].default_value:.1f}"
                if b.inputs["Emission Strength"].default_value > 0:
                    tekst += ", geeft licht"
            regels.append(tekst)
    return regels


def render(pad, camera_doel):
    s = bpy.context.scene
    d = bpy.data.cameras.new("Camera")
    d.lens = 46
    c = bpy.data.objects.new("Camera", d)
    s.collection.objects.link(c)
    c.location = Vector((9.5, -11, 7.5))
    c.rotation_euler = (Vector(camera_doel) - c.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera = c
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y = 960, 720
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    s.render.filepath = str(pad)
    bpy.ops.render.render(write_still=True)


uit = []
for g in GEVALLEN:
    leeg()
    bpy.ops.object.select_all(action='DESELECT')
    vloerloos = g["id"].startswith("textuur")
    if not vloerloos:
        vloer()
    g["bouw"]()
    if g["licht"]:
        g["licht"]()
    else:
        lamp()
    regels = feiten()
    pad = DOEL / f"{g['id']}.png"
    render(pad, (0, 0, 2.3))
    if BLENDS:  # voor gui_creatief_meting: dezelfde scene, maar dan bekeken zoals de student hem ziet
        bpy.ops.wm.save_as_mainfile(filepath=str(pad.with_suffix(".blend")), copy=True, check_existing=False)
    uit.append({k: g[k] for k in ("id", "opdracht", "criteria", "kent", "verwacht", "uitleg")} | {"feiten": regels, "render": pad.name})
    print("GEMAAKT", g["id"], len(regels), "feiten", flush=True)
(DOEL / "testset.json").write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
print("KLAAR", len(uit), flush=True)
