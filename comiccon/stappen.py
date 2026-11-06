# SPDX-License-Identifier: GPL-3.0-or-later
"""Een begeleide stap en de voortgang binnen een scène.

Een stap is klaar als zijn controle waar is. Controles kijken naar de toestand, niet naar knoppen:
"Pressure is anders dan bij het begin van de stap en daarna is de tijdlijn gaan lopen".
"""


class Stap:
    def __init__(self, tekst, klaar, *, blender="", markeer=(), tab=None):
        self.tekst = tekst          # wat de bezoeker moet doen (groot in beeld)
        self.klaar = klaar          # functie(voortgang) → bool
        self.blender = blender      # "In echte Blender: ..." (klein eronder)
        self.markeer = set(markeer)  # welke knoppen of velden oplichten
        self.tab = tab              # Properties-tab die bij deze stap opengaat, bijv. 'PHYSICS'


class Voortgang:
    """Per scène: welke stap, en wat er sinds het begin van die stap is gebeurd."""

    def __init__(self, scene_def):
        self.scene_def = scene_def
        self.stap = 0
        self.begin = {}
        self.frames_gezien = set()
        self.gerenderd = False
        self.goed_tot = 0.0       # tot wanneer "Goed zo!" in beeld staat

    def nieuwe_stap(self, scene):
        self.begin = self.momentopname(scene)
        self.frames_gezien = set()

    def momentopname(self, scene):
        groep = self.scene_def.instellingen(scene)
        uit = {}
        for naam in groep.bl_rna.properties.keys():
            if naam in {"rna_type", "name"}:
                continue
            waarde = getattr(groep, naam)
            if hasattr(waarde, "__len__") and not isinstance(waarde, str):
                waarde = tuple(round(x, 4) for x in waarde)
            elif isinstance(waarde, float):
                waarde = round(waarde, 4)
            elif not isinstance(waarde, (int, str, bool)):
                continue  # bijv. een verwijzing naar een object
            uit[naam] = waarde
        return uit

    # --- controles voor in Stap.klaar ------------------------------------------------------

    def veranderd(self, *namen, scene=None):
        nu = self.momentopname(scene or self._scene)
        return any(nu.get(n) != self.begin.get(n) for n in namen)

    def afgespeeld(self, frames=20):
        """De tijdlijn heeft minstens zoveel verschillende frames laten zien sinds het begin van de stap."""
        return len(self.frames_gezien) >= frames

    # De motor zet _scene vlak voor het controleren.
    _scene = None
