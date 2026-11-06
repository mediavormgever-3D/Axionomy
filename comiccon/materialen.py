# SPDX-License-Identifier: GPL-3.0-or-later
"""Hulp om materialen met nodes te bouwen, en de materialen die meer scènes gebruiken."""

import bpy


def nieuw(naam):
    """Leeg materiaal met alleen een Material Output. Bestaat de naam al, dan wordt hij hergebruikt en leeggemaakt."""
    mat = bpy.data.materials.get(naam) or bpy.data.materials.new(naam)
    if mat.node_tree is None:  # Blender 5: materialen hebben altijd nodes, maar voor de zekerheid
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    uit = nodes.new('ShaderNodeOutputMaterial')
    uit.location = (400, 0)
    return mat, uit


def principled(naam, **invoer):
    mat, uit = nieuw(naam)
    bsdf = mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    mat.node_tree.links.new(bsdf.outputs["BSDF"], uit.inputs["Surface"])
    zet(bsdf, **invoer)
    return mat, bsdf


def zet(node, **invoer):
    """Invoer van een node op naam zetten: zet(bsdf, Roughness=0.2, **{"Base Color": (1, 0, 0, 1)})."""
    for naam, waarde in invoer.items():
        node.inputs[naam.replace("_", " ")].default_value = waarde


def kleur4(rgb):
    return (rgb[0], rgb[1], rgb[2], 1.0)


def ramp(nodes, kleuren, interpolatie='CONSTANT'):
    """Color Ramp met gelijk verdeelde kleuren."""
    r = nodes.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = interpolatie
    el = r.color_ramp.elements
    while len(el) > 1:
        el.remove(el[-1])
    for i, kleur in enumerate(kleuren):
        e = el[0] if i == 0 else el.new(i / len(kleuren))
        e.position = i / len(kleuren)
        e.color = kleur4(kleur)
    return r


CONFETTI_KLEUREN = [(1.0, 0.18, 0.35), (1.0, 0.78, 0.05), (0.1, 0.75, 1.0), (0.35, 0.95, 0.3),
                    (0.75, 0.3, 1.0), (1.0, 0.45, 0.05), (1.0, 1.0, 1.0)]


def confetti():
    """Elk snippertje een andere kleur: Object Info ▸ Random geeft elke kopie (instance) een eigen getal."""
    mat, bsdf = principled("Confetti", Roughness=0.35, Metallic=0.3)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    info = nodes.new('ShaderNodeObjectInfo')
    info.location = (-600, 0)
    r = ramp(nodes, CONFETTI_KLEUREN)
    r.location = (-350, 0)
    links.new(info.outputs["Random"], r.inputs["Fac"])
    links.new(r.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def emissie(naam, kleur, sterkte=1.0):
    mat, uit = nieuw(naam)
    em = mat.node_tree.nodes.new('ShaderNodeEmission')
    zet(em, Color=kleur4(kleur), Strength=sterkte)
    mat.node_tree.links.new(em.outputs["Emission"], uit.inputs["Surface"])
    return mat
