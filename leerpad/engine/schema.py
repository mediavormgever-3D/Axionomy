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
}

# Mechanisme → verplichte velden in het UI-register (§2.4). Elk item mag ook `toetsen` hebben.
MECHANISMEN = {
    "toets": {"toetsen"},
    "overlay": {"eigenschap"},
    "gizmo": {"eigenschap"},
    "leerpadknop": {"knop"},
}

LEERPADKNOPPEN = {"beginbeeld"}

TOETSVELDEN = {"keymap", "operator", "toets", "waarde", "shift", "ctrl", "alt", "elke_modifier"}

STAPSOORTEN = {"gewoon", "eindopdracht", "terugblik"}

STAPVELDEN = {"id", "tekst", "nieuw", "klaar_als", "hint", "soort", "aanwijzen", "vereist_scene",
              "tijdelijk_uit", "herhaling", "verdieping", "mag_al_waar", "beginbeeld", "nieuwe_scene"}

AANWIJZEN = {"punt", "punten", "doos", "assen"}

LESVELDEN = {"id", "nummer", "titel", "leerdoel", "vereist", "demo", "beginscene", "beginbeeld", "stappen"}

BEGINSCENE_SOORTEN = {"kubus", "pijl"}
