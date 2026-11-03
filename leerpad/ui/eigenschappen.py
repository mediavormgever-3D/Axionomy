# SPDX-License-Identifier: GPL-3.0-or-later
"""Het Properties-editor-filter: alleen ontgrendelde tabs en panels (§2.4).

Tabs gaan aan en uit met `SpaceProperties.show_properties_*` (zie onthulling). Panels binnen
een tab filteren we met een eigen poll(). Blender roept poll() alleen aan als die al bestond toen
het panel werd geregistreerd (rna_ui.cc: `pt->poll = have_function ? panel_poll : nullptr`), en de
meeste panels van de Object-tab hebben er geen. Daarom registreren we die panels één keer opnieuw,
met een poll() die eerst kijkt of het panel ontgrendeld is. Bij unregister gaat alles terug.

De Material-tab krijgt twee eigen panels in plaats van Blenders panels: de materiaalkeuze
(dezelfde knop New en dezelfde lijst als in Blender) en *Surface* met alleen de ontgrendelde
invoer van de Principled BSDF. Blenders Surface-panel toont alle 30 invoeren in één keer.
"""

import bpy

# Tabs (bl_context) waarvan we de panels filteren. Een nieuwe tab hier toevoegen = één regel.
GEFILTERDE_CONTEXTEN = {"object", "material", "output"}

# Shader-nodes waarvan de Material-tab alleen ontgrendelde invoer toont (UI-register, mechanisme invoer).
# Andere shaders (bijv. Emission) hebben maar een paar invoeren; die tonen we helemaal.
GEFILTERDE_NODES = {"ShaderNodeBsdfPrincipled"}

_gepatcht = []   # (klasse, oorspronkelijke poll uit __dict__ of None)


def _interface():
    from ..engine.motor import M
    return M.interface


def _met_materiaal(context):
    obj = context.object
    return obj is not None and obj.type in {'MESH', 'CURVE', 'SURFACE', 'META', 'FONT'}


class LEERPAD_PT_materiaal(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "material"
    bl_label = "Material"
    bl_options = {'HIDE_HEADER'}

    @classmethod
    def poll(cls, context):
        return _met_materiaal(context)

    def draw(self, context):
        self.layout.template_ID(context.object, "active_material", new="material.new")


class LEERPAD_PT_oppervlak(bpy.types.Panel):
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "material"
    bl_label = "Surface"

    @classmethod
    def poll(cls, context):
        return _met_materiaal(context) and context.object.active_material is not None

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        mat = context.object.active_material
        uitvoer = next((n for n in mat.node_tree.nodes
                        if n.bl_idname == 'ShaderNodeOutputMaterial' and n.is_active_output), None)
        oppervlak = uitvoer.inputs.get("Surface") if uitvoer is not None else None
        if oppervlak is None or not oppervlak.is_linked:
            layout.label(text="Surface: None")
            return
        shader = oppervlak.links[0].from_node
        layout.label(text=shader.name, icon='NODE_MATERIAL')
        zichtbaar = _interface().invoer.get(shader.bl_idname, set())
        for socket in shader.inputs:
            if not socket.enabled or socket.hide or not hasattr(socket, "default_value"):
                continue
            if shader.bl_idname in GEFILTERDE_NODES and socket.name not in zichtbaar:
                continue
            if socket.is_linked:  # bijv. een Image Texture aan Base Color: toon waar hij vandaan komt
                rij = layout.row()
                rij.label(text=socket.name)
                rij.label(text=socket.links[0].from_node.name, icon='LINKED')
            else:
                layout.prop(socket, "default_value", text=socket.name)


EIGEN_PANELS = (LEERPAD_PT_materiaal, LEERPAD_PT_oppervlak)


def _alle_panels(basis=bpy.types.Panel):
    for klasse in basis.__subclasses__():
        yield klasse
        yield from _alle_panels(klasse)


def _diepte(klasse, op_naam):
    diepte, ouder = 0, getattr(klasse, "bl_parent_id", "")
    while ouder and ouder in op_naam and diepte < 10:
        diepte += 1
        ouder = getattr(op_naam[ouder], "bl_parent_id", "")
    return diepte


def _maak_poll(oud):
    def poll(klasse, context):
        if klasse.__name__ not in _interface().panels:
            return False
        if oud is None:
            return True
        return oud.__get__(None, klasse)(context)
    return classmethod(poll)


def register():
    # Eerst onze eigen panels, zodat het filter ze meteen meeneemt.
    for klasse in EIGEN_PANELS:
        bpy.utils.register_class(klasse)
    doelen = {k.__name__: k for k in _alle_panels()
              if getattr(k, "bl_space_type", "") == 'PROPERTIES' and getattr(k, "bl_context", "") in GEFILTERDE_CONTEXTEN
              and getattr(k, "is_registered", False)}
    volgorde = sorted(doelen.values(), key=lambda k: _diepte(k, doelen))
    for klasse in reversed(volgorde):          # eerst de kinderen eraf
        bpy.utils.unregister_class(klasse)
    for klasse in volgorde:                    # dan ouders vóór kinderen terug
        oud = klasse.__dict__.get("poll")
        _gepatcht.append((klasse, oud))
        # Een poll() uit een Python-basisklasse (bijv. PropertyPanel) blijft gelden; die van
        # bpy.types.Panel zelf is geen Python-functie en tellen we niet mee.
        geerfd = oud if oud is not None else next(
            (b.__dict__["poll"] for b in klasse.__mro__[1:]
             if "poll" in b.__dict__ and b.__module__ not in ("bpy.types", "bpy_types")), None)
        klasse.poll = _maak_poll(geerfd)
        bpy.utils.register_class(klasse)


def unregister():
    for klasse, _ in reversed(_gepatcht):
        bpy.utils.unregister_class(klasse)
    for klasse, oud in _gepatcht:
        if oud is None:
            del klasse.poll
        else:
            klasse.poll = oud
        bpy.utils.register_class(klasse)
    _gepatcht.clear()
    for klasse in reversed(EIGEN_PANELS):
        if getattr(klasse, "is_registered", False):
            bpy.utils.unregister_class(klasse)
