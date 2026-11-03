# SPDX-License-Identifier: GPL-3.0-or-later
"""Wat lessen en het UI-register mogen bevatten. Zonder bpy, zodat de validator overal draait."""

# Predicaat → vorm van het argument:
#   "tekst"      één woord (bijv. knop: verder)
#   "vlag"       true
#   "lijst"      lijst van predicaten (alle, een_van)
#   "predicaat"  één predicaat (niet)
#   dict         {"verplicht": {...}, "optioneel": {...}} velden
PREDICATEN = {
    "knop": "tekst",
    "leerpadknop_gebruikt": "tekst",
    "ongedaan_gemaakt": "vlag",
    "alle": "lijst",
    "een_van": "lijst",
    "niet": "predicaat",
    # Kijken (viewport)
    "kijkrichting_veranderd": {"verplicht": {"minimaal"}, "optioneel": set()},
    "kijkt_van_onder": {"verplicht": set(), "optioneel": {"diepte"}},
    "kijkt_van_boven": {"verplicht": set(), "optioneel": {"marge"}},
    "kijkt_langs_as": {"verplicht": {"as"}, "optioneel": {"marge"}},
    "as_horizontaal": {"verplicht": {"as"}, "optioneel": {"marge"}},
    "afstand_veranderd": {"verplicht": {"minimaal"}, "optioneel": set()},
    "kijkpunt_verschoven": {"verplicht": {"minimaal"}, "optioneel": {"relatief"}},
    "punt_dichtbij": {"verplicht": {"punt", "afstand"}, "optioneel": {"midden"}},
    "punten_bekeken": {"verplicht": {"punten", "afstand"}, "optioneel": {"midden"}},
    # Objecten
    "bestaat": {"verplicht": {"object"}, "optioneel": set()},
    "geselecteerd": {"verplicht": {"object"}, "optioneel": set()},
    "verplaatst": {"verplicht": {"object", "as", "minimaal"}, "optioneel": set()},
    "niet_verplaatst": {"verplicht": {"object", "assen"}, "optioneel": {"marge"}},
    "verplaatst_over_assen": {"verplicht": {"object", "aantal"}, "optioneel": {"per_as"}},
    "verplaatst_langs_een_as": {"verplicht": {"object", "minimaal"}, "optioneel": {"marge"}},
    "positie_bij": {"verplicht": {"object", "punt", "afstand"}, "optioneel": set()},
    "modaal_geannuleerd": {"verplicht": {"operator", "object"}, "optioneel": set()},
    "perspectief": {"verplicht": {"is"}, "optioneel": set()},
    "gedraaid": {"verplicht": {"object", "minimaal"}, "optioneel": {"maximaal", "as"}},
    "geschaald": {"verplicht": {"object"}, "optioneel": {"as", "factor", "verschil", "marge"}},
    "schaal_bij": {"verplicht": {"object", "schaal"}, "optioneel": {"marge"}},
    "wijst_naar": {"verplicht": {"object", "punt"}, "optioneel": {"as", "marge"}},
    "gereedschap_actief": "tekst",
    "eigenschap": {"verplicht": {"pad"}, "optioneel": {"is", "groter_dan", "kleiner_dan"}},
    "cursor_bij": {"verplicht": {"punt", "afstand"}, "optioneel": set()},
    "punt_van_object_bij": {"verplicht": {"object", "lokaal", "punt", "afstand"}, "optioneel": set()},
    "verplaatst_lokaal": {"verplicht": {"object", "as", "minimaal"}, "optioneel": {"marge"}},
    "aantal": {"verplicht": set(), "optioneel": {"minimaal", "maximaal", "naam_begint", "soort"}},
    "hoogste_punt": {"verplicht": {"minimaal"}, "optioneel": set()},
    "verborgen": {"verplicht": {"object"}, "optioneel": set()},
    "meer_objecten": {"verplicht": {"minimaal"}, "optioneel": {"naam_begint", "soort"}},
    "minder_objecten": {"verplicht": {"minimaal"}, "optioneel": set()},
    "object_eigenschap": {"verplicht": {"object", "pad"}, "optioneel": {"is", "bij", "marge", "graden", "groter_dan", "kleiner_dan"}},
    "actief": {"verplicht": {"object"}, "optioneel": set()},
    "ouder_is": {"verplicht": {"object", "ouder"}, "optioneel": set()},
    "collectie": {"verplicht": {"naam"}, "optioneel": {"minimaal_objecten"}},
    "collectie_verborgen": {"verplicht": {"naam"}, "optioneel": set()},
    # Edit Mode en de mesh zelf
    "modus_is": "tekst",
    "selectiemodus": "tekst",
    "mesh_selectie": {"verplicht": {"object", "soort"}, "optioneel": {"minimaal", "maximaal", "alle_boven", "alle_onder", "alles"}},
    "mesh_aantal": {"verplicht": {"object", "soort"}, "optioneel": {"minimaal", "maximaal"}},
    "mesh_gegroeid": {"verplicht": {"object", "soort", "minimaal"}, "optioneel": set()},
    "mesh_vervormd": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "hoogste_vertex": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "punt_boven": {"verplicht": {"object", "hoogte", "breedte"}, "optioneel": set()},
    "mesh_breedte": {"verplicht": {"object", "as", "minimaal"}, "optioneel": set()},
    "normalen_buiten": {"verplicht": {"object"}, "optioneel": set()},
    "modifier": {"verplicht": {"object", "soort"}, "optioneel": set()},
    "modifier_eigenschap": {"verplicht": {"object", "soort", "pad"}, "optioneel": {"is", "bij", "groter_dan", "kleiner_dan"}},
    "glad": {"verplicht": {"object"}, "optioneel": set()},
    "properties_tab": "tekst",
    "hol": {"verplicht": {"object", "diepte"}, "optioneel": set()},
    # Camera, render en animatie
    "in_camerabeeld": {"verplicht": {"object"}, "optioneel": {"marge"}},
    "gerenderd": "vlag",
    "animatie_gerenderd": "vlag",
    "keyframes": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "bestand_bewaard": {"verplicht": {"extensies"}, "optioneel": set()},
    "speelt": "vlag",
    # Materialen en de Shader Editor
    "materiaal": {"verplicht": {"object"}, "optioneel": set()},
    "shader_invoer": {"verplicht": {"object", "invoer"},
                      "optioneel": {"node", "minimaal", "maximaal", "veranderd", "gekoppeld"}},
    "kleuren_verschillend": {"verplicht": {"objecten"}, "optioneel": {"afstand"}},
    "node_bestaat": {"verplicht": {"object", "node"}, "optioneel": {"minimaal", "afbeelding", "boom"}},
    "node_verbonden": {"verplicht": {"object", "van", "naar"}, "optioneel": {"uitvoer", "invoer", "boom"}},
    "node_geselecteerd": {"verplicht": {"object", "node"}, "optioneel": {"boom"}},
    "node_invoer": {"verplicht": {"object", "node", "invoer"}, "optioneel": {"boom", "niet", "groter_dan", "kleiner_dan"}},
    "instances": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "afbeelding_non_color": {"verplicht": {"object", "naam_begint"}, "optioneel": set()},
    "node_verplaatst": {"verplicht": {"object", "node", "minimaal"}, "optioneel": set()},
    "node_beeld_veranderd": {"verplicht": {"minimaal"}, "optioneel": set()},
    "kleurverloop_gekleurd": {"verplicht": {"object"}, "optioneel": set()},
    "node_afbeelding": {"verplicht": {"object"}, "optioneel": {"soort", "naam_begint"}},
    # UV-mapping
    "uv_veranderd": {"verplicht": {"object"}, "optioneel": {"minimaal"}},
    "uv_grootte": {"verplicht": {"object"}, "optioneel": {"kleiner_dan", "groter_dan"}},
    "uv_beeld_veranderd": {"verplicht": {"minimaal"}, "optioneel": set()},
    "seams": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "uv_eilanden": {"verplicht": {"object"}, "optioneel": {"minimaal", "maximaal"}},
    "uv_niet_uitgerekt": {"verplicht": {"object"}, "optioneel": {"marge"}},
    # Animatie
    "keyframe_op": {"verplicht": {"object", "frame"}, "optioneel": {"later"}},
    "fcurve_waarde": {"verplicht": {"object", "pad", "frame"}, "optioneel": {"index", "minimaal", "maximaal"}},
    "animatie_verandert": {"verplicht": {"object", "pad", "minimaal"}, "optioneel": set()},
    "interpolatie": {"verplicht": {"object", "soort"}, "optioneel": {"pad"}},
    "keyframes_geselecteerd": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "handle_soort": {"verplicht": {"object", "pad", "frame", "soort"}, "optioneel": {"index"}},
    "botten": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "pose_gedraaid": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "gewichten": {"verplicht": {"object", "armatuur"}, "optioneel": set()},
    # Geavanceerd modelleren
    "kwast_grootte_veranderd": "vlag",
    "kwast_anders": "vlag",
    "klei_richting": {"verplicht": {"object", "richting", "minimaal"}, "optioneel": set()},
    "vlakken": {"verplicht": {"object"}, "optioneel": {"minimaal", "maximaal"}},
    "curve_punten": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "curve_vervormd": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "curve_dikte": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "boolean_met": {"verplicht": {"object", "mes"}, "optioneel": set()},
    # Simulaties
    "rigid_body": {"verplicht": {"object"}, "optioneel": {"soort"}},
    "hoogte": {"verplicht": {"object"}, "optioneel": {"minimaal", "maximaal"}},
    "simulatie_vervormd": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "mesh_hoogste": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    "deeltjes_ver": {"verplicht": {"object", "minimaal"}, "optioneel": set()},
    # Afwerking
    "strips": {"verplicht": set(), "optioneel": {"minimaal", "maximaal"}},
    "strips_op_rij": "vlag",
}

# Mechanisme → verplichte velden in het UI-register (§2.4). Elk item mag ook `toetsen` hebben.
MECHANISMEN = {
    "toets": {"toetsen"},
    "overlay": {"eigenschap"},
    "gizmo": {"eigenschap"},
    "leerpadknop": {"knop"},
    "regio": {"eigenschap"},          # bijv. show_region_toolbar van de 3D-viewport
    "gereedschap": {"tools"},         # tool-ID's in de Toolbar, bijv. builtin.move
    "header": {"element"},            # element in de header van de 3D-viewport
    "menu": {"menu", "items"},        # items in een menu, bijv. VIEW3D_MT_add
    "editor": {"soort"},              # een extra editor naast de viewport, bijv. OUTLINER
    "panel": {"panels"},              # panels in de Properties-editor (en eventueel `tabs`)
    "voorkeur": {"pad"},              # een Blender-voorkeur die aan gaat, bijv. view.show_navigate_ui
    "invoer": {"node", "invoer"},     # invoer van een shader-node in de Material-tab, bijv. Base Color
}

VOORKEUREN = {"view.show_navigate_ui"}

# Tabs van de Properties-editor → de eigenschap die de tab zichtbaar maakt.
PROPERTIES_TABS = {
    "TOOL": "show_properties_tool", "RENDER": "show_properties_render", "OUTPUT": "show_properties_output",
    "VIEW_LAYER": "show_properties_view_layer", "SCENE": "show_properties_scene", "WORLD": "show_properties_world",
    "COLLECTION": "show_properties_collection", "OBJECT": "show_properties_object",
    "CONSTRAINT": "show_properties_constraints", "MODIFIER": "show_properties_modifiers", "DATA": "show_properties_data",
    "BONE": "show_properties_bone", "BONE_CONSTRAINT": "show_properties_bone_constraints",
    "MATERIAL": "show_properties_material", "TEXTURE": "show_properties_texture",
    "PARTICLES": "show_properties_particles", "PHYSICS": "show_properties_physics",
}

HEADER_ELEMENTEN = {"pivot", "orientatie", "modus", "selectiemodus", "xray", "shading", "sculpt"}
EDITORS = {"OUTLINER", "PROPERTIES", "TIMELINE", "SHADER", "UV", "GRAPH", "GEOMETRIE", "COMPOSITOR", "VIDEO"}

LEERPADKNOPPEN = {"beginbeeld"}

TOETSVELDEN = {"keymap", "operator", "toets", "waarde", "shift", "ctrl", "alt", "elke_modifier"}

STAPSOORTEN = {"gewoon", "eindopdracht", "terugblik"}

STAPVELDEN = {"id", "tekst", "nieuw", "klaar_als", "hint", "soort", "aanwijzen", "vereist_scene",
              "tijdelijk_uit", "herhaling", "verdieping", "mag_al_waar", "beginbeeld", "nieuwe_scene", "scene_erbij"}

AANWIJZEN = {"punt", "punten", "doos", "assen"}

LESVELDEN = {"id", "nummer", "titel", "leerdoel", "vereist", "demo", "beginscene", "beginbeeld", "stappen", "render",
             "weergave", "uit", "compositor"}

# Viewport Shading bij het begin van een hoofdstuk (standaard SOLID; materialen zie je pas in MATERIAL).
WEERGAVEN = {"SOLID", "MATERIAL", "RENDERED", "WIREFRAME"}

BEGINSCENE_SOORTEN = {"kubus", "pijl", "plank", "bol", "cilinder", "camera", "licht", "buis", "klei", "doek"}

# Een object in de beginscene kan een materiaal krijgen: `materiaal: {kleur: [r, g, b], ...}`.
MATERIAALVELDEN = {"naam", "kleur", "metallic", "roughness", "textuur", "gloed"}
