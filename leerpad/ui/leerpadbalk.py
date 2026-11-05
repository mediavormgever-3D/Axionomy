# SPDX-License-Identifier: GPL-3.0-or-later
"""De leerpadbalk: vervangt de inhoud van Blenders Topbar (D-05), plus de knoppen erin.

De knoppen zijn echte Blender-operators; ze roepen alleen de motor aan. Klikken in de balk
werkt zonder sneltoetsen, want knoppen en menu's in een header gaan via de UI, niet via de
keymaps die de whitelist dichtzet.
"""

import bpy

from .. import NAAM
from ..engine import taal, testfeedback, verdieping
from ..engine.taal import T

_topbar_origineel = None


def _motor():
    from ..engine.motor import M
    return M


class LEERPAD_HT_balk(bpy.types.Header):
    bl_space_type = 'TOPBAR'

    def draw(self, context):
        # De Topbar heeft een linker- en een rechterregio; rechts tonen we niets.
        if context.region.alignment == 'RIGHT':
            return
        m = _motor()
        layout = self.layout
        layout.label(text=NAAM)
        layout.separator(type='LINE')
        les, stap = m.les, m.stap

        if m.modus == "fout":
            layout.alert = True
            layout.label(text=T("Fout in de lessen"), icon='ERROR')
            return
        if les is None:
            return

        sub = layout.row()
        sub.ui_units_x = 6.5  # anders kapt Blender het label af door het icoon ("Hoofdstukk...")
        sub.menu("LEERPAD_MT_hoofdstukken", text=T("Hoofdstukken"), icon='COLLAPSEMENU')
        if m.verdieping is None and m.verdieping_hoofdstukken():
            sub = layout.row()
            sub.ui_units_x = 5.5
            sub.enabled = m.modus in ("stap", "goed", "creatief")
            sub.menu("LEERPAD_MT_verdiepingen", text=T("Verdieping"), icon='BOOKMARKS')
        layout.label(text=f"H{les['nummer']:02d} {les['titel']}")
        if m.modus in ("stap", "goed"):
            layout.label(text=T("Stap {} van {}").format(m.stap_i + 1, len(les["stappen"])))

        rij = layout.row(align=True)
        if m.modus == "demo":
            rij.operator("leerpad.demo_overslaan", text=T("Demo overslaan"), icon='FF')
        if m.modus == "vrij" or (m.verdieping is not None and m.modus in ("stap", "goed")):
            rij.operator("leerpad.terug_naar_leerpad", text=T("Terug naar leerpad"), icon='LOOP_BACK')
        if m.modus == "creatief":
            sub = rij.row(align=True)
            sub.enabled = m.creatief.status() is None
            sub.operator("leerpad.creatieve_tip", text=T("Geef me een tip"), icon='LIGHT')
            rij.operator("leerpad.herhaal", text=T("Herhaal opdracht"), icon='FILE_REFRESH')
            rij.operator("leerpad.creatief_verder", text=T("Volgend hoofdstuk"), icon='TRIA_RIGHT')
        if m.modus == "stap" and stap and "knop" in str(stap.get("klaar_als")):
            rij.operator("leerpad.verder", text=T("Verder"), icon='TRIA_RIGHT')
        if "beginbeeld" in m.interface.knoppen:
            sub = rij.row(align=True)
            sub.alert = m.modus == "stap" and stap.get("nieuw") == "leerpadknop.beginbeeld"
            sub.operator("leerpad.beginbeeld", text=T("Beginbeeld"), icon='HOME')

        layout.separator(type='LINE')
        rij = layout.row(align=True)
        rij.enabled = m.modus in ("stap", "goed")
        rij.operator("leerpad.hint", text=T("Hint"), icon='QUESTION')
        rij.operator("leerpad.herhaal", text=T("Herhaal uitleg"), icon='FILE_REFRESH')
        rij.operator("leerpad.reset_stap", text=T("Reset stap"), icon='LOOP_BACK')
        rij = layout.row(align=True)
        rij.enabled = m.modus in ("stap", "goed")
        rij.operator("leerpad.vorig_hoofdstuk", text=T("Vorig hoofdstuk"), icon='REW')
        if les.get("demo"):
            rij.operator("leerpad.bekijk_demo", text=T("Bekijk demo"), icon='PLAY')

        if stap and stap.get("soort") == "terugblik" and m.modus == "stap":
            layout.separator(type='LINE')
            rij = layout.row(align=True)
            if stap.get("herhaling") or stap.get("verdieping"):
                sub = rij.row(align=True)
                sub.ui_units_x = 10  # anders kapt Blender het label af
                sub.menu("LEERPAD_MT_terugblik", text=T("Herhaling en verdieping"), icon='BOOKMARKS')
            rij.operator("leerpad.vrij_spelen", text=T("Vrij spelen"), icon='MESH_CUBE')

        layout.separator_spacer()
        if testfeedback.actief():
            # Alleen in een testversie (D-78): een opmerking met hoofdstuk, stap en schermafdruk.
            n = testfeedback.aantal()
            sub = layout.row()
            sub.ui_units_x = 6 if n else 5
            sub.menu("LEERPAD_MT_feedback", text=f"Feedback ({n})" if n else "Feedback", icon='TEXT')
        if m.interface.menu.get("LEERPAD_MT_export"):
            sub = layout.row()
            sub.ui_units_x = 4.5  # anders kapt Blender het label af door het icoon ("Exp...")
            sub.menu("LEERPAD_MT_export", text="Export", icon='EXPORT')
        sub = layout.row()
        sub.ui_units_x = 3.5
        sub.menu("LEERPAD_MT_taal", text=taal.huidig().upper(), icon='WORLD')
        layout.operator("leerpad.voortgangskaart", text=T("Voortgangskaart"), icon='IMAGE_DATA')


class LEERPAD_MT_terugblik(bpy.types.Menu):
    bl_label = "Herhaling en verdieping"

    def draw(self, context):
        stap = _motor().stap or {}
        layout = self.layout
        if stap.get("herhaling"):
            layout.label(text=T("Herhaling"))
            for item in stap["herhaling"]:
                op = layout.operator("leerpad.ga_naar", text=item["titel"], icon='LOOP_BACK')
                op.hoofdstuk = item["hoofdstuk"]
                op.stap = item.get("stap", "")
        if stap.get("verdieping"):
            if stap.get("herhaling"):
                layout.separator()
            layout.label(text=T("Verdieping (opent in je browser)"))
            for item in stap["verdieping"]:
                op = layout.operator("wm.url_open", text=item["titel"], icon='URL')
                op.url = item["url"]


class LEERPAD_MT_export(bpy.types.Menu):
    """Blenders eigen export-vensters. De balk vervangt de Topbar (D-05), dus File ▸ Export is er niet."""
    bl_label = "Export"

    def draw(self, context):
        from .. import platform
        self.layout.operator_context = 'INVOKE_DEFAULT'
        for item in _motor().interface.menu.get("LEERPAD_MT_export", []):
            op = self.layout.operator(item["operator"], text=item["tekst"], icon=item.get("icoon", 'NONE'))
            op.filepath = str(platform.afbeeldingenmap() / item["bestand"])  # meteen de map voor Canvas


class LEERPAD_MT_verdiepingen(bpy.types.Menu):
    """Dieper op een onderwerp ingaan: per hoofdstuk waar de student aan begonnen is (D-74)."""
    bl_label = "Verdieping"

    def draw(self, context):
        m = _motor()
        layout = self.layout
        for i, les in enumerate(m.verdieping_hoofdstukken()):
            if i:
                layout.separator()
            layout.label(text=f"H{les['nummer']:02d} {les['titel']}")
            for v in les["_verdiepingen"]:
                klaar = m.voortgang["verdiepingen"].get(v["id"], {}).get("status") == "klaar"
                tekst = f"{T(verdieping.SOORTEN[v['soort']])}: {v['titel']} ({v['minuten']} min)"
                layout.operator("leerpad.verdieping", text=tekst, icon='CHECKMARK' if klaar else verdieping.ICONEN[v["soort"]]).verdieping = v["id"]


class LEERPAD_MT_feedback(bpy.types.Menu):
    """Testversie (D-78): opmerking maken, alles als één zip klaarzetten, de map openen."""
    bl_label = "Feedback"

    def draw(self, context):
        layout = self.layout
        n = testfeedback.aantal()
        layout.operator("leerpad.feedback", text=T("Opmerking maken"), icon='TEXT')
        sub = layout.row()
        sub.enabled = n > 0
        sub.operator("leerpad.feedback_versturen", text=T("Feedback versturen ({})").format(n), icon='EXPORT')
        layout.operator("leerpad.feedback_map", text=T("Map met feedback openen"), icon='FILE_FOLDER')


_soorten_cache = {}


def _soorten(self, context):
    # Blender bewaart de teksten van een dynamische lijst niet zelf; daarom een cache per taal.
    code = taal.huidig()
    if code not in _soorten_cache:
        _soorten_cache[code] = [(sleutel, T(tekst), "") for sleutel, tekst in testfeedback.SOORTEN]
    return _soorten_cache[code]


def _tijdelijke_melding(m, tekst, seconden=5.0):
    m.melding = tekst

    def weg():
        if m.melding == tekst:
            m.melding = None
            ververs()
        return None
    bpy.app.timers.register(weg, first_interval=seconden)


class LEERPAD_OT_feedback(bpy.types.Operator):
    """Een opmerking van een tester. De schermafdruk is van het moment van klikken, zonder dit venster."""
    bl_idname = "leerpad.feedback"
    bl_label = "Feedback"
    bl_description = "Schrijf op wat je opvalt. Hoofdstuk, stap en een schermafdruk gaan vanzelf mee"

    soort: bpy.props.EnumProperty(items=_soorten, name="Soort")
    tekst: bpy.props.StringProperty(name="Opmerking", maxlen=2000)

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    @classmethod
    def poll(cls, context):
        return testfeedback.actief()

    def invoke(self, context, event):
        testfeedback.maak_schermafdruk(context.window, testfeedback.bezig_pad())
        self.tekst = ""
        return context.window_manager.invoke_props_dialog(self, width=560, title=T("Feedback"), confirm_text=T("Bewaar"))

    def draw(self, context):
        m = _motor()
        layout = self.layout
        if m.les:
            plek = f"H{m.les['nummer']:02d} {m.les['titel']}"
            if m.stap and m.modus in ("stap", "goed"):
                plek += " · " + T("Stap {} van {}").format(m.stap_i + 1, len(m.les["stappen"]))
            layout.label(text=plek, icon='BOOKMARKS')
        layout.label(text=T("Wat wil je kwijt? Hoofdstuk, stap en een schermafdruk gaan vanzelf mee."))
        layout.row().prop(self, "soort", expand=True)
        layout.prop(self, "tekst", text="")
        layout.label(text=T("Daarna: Feedback, Feedback versturen. Dan krijg je één zip om te mailen."), icon='INFO')

    def execute(self, context):
        m = _motor()
        pad = testfeedback.bezig_pad()
        if not pad.exists():  # zonder dialoog (een test of script): nu de schermafdruk
            testfeedback.maak_schermafdruk(context.window or bpy.context.window_manager.windows[0], pad)
        testfeedback.bewaar(m, self.soort, self.tekst, pad)
        _tijdelijke_melding(m, T("Feedback bewaard ({} klaar om te versturen).").format(testfeedback.aantal()))
        ververs()
        return {'FINISHED'}

    def cancel(self, context):
        testfeedback.bezig_pad().unlink(missing_ok=True)


class LEERPAD_OT_feedback_versturen(bpy.types.Operator):
    bl_idname = "leerpad.feedback_versturen"
    bl_label = "Feedback versturen"
    bl_description = "Maak één zip van alle opmerkingen en open de map. Mail die zip naar je docent"

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    @classmethod
    def poll(cls, context):
        return testfeedback.actief() and testfeedback.aantal() > 0

    def execute(self, context):
        m = _motor()
        zippad = testfeedback.verstuur(m.voortgang.get("naam") or "")
        if zippad is not None:
            _tijdelijke_melding(m, T("Klaar: {}. Mail dit bestand naar je docent.").format(zippad.name), 8.0)
            testfeedback.open_map()
        ververs()
        return {'FINISHED'}


class LEERPAD_OT_feedback_map(bpy.types.Operator):
    bl_idname = "leerpad.feedback_map"
    bl_label = "Map met feedback openen"
    bl_description = "Open de map Afbeeldingen, Axionomy, Feedback"

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    @classmethod
    def poll(cls, context):
        return testfeedback.actief()

    def execute(self, context):
        testfeedback.open_map()
        return {'FINISHED'}


class LEERPAD_MT_taal(bpy.types.Menu):
    bl_label = "Taal / Language"

    def draw(self, context):
        for code, naam in taal.TALEN.items():
            op = self.layout.operator("leerpad.kies_taal", text=naam, icon='CHECKMARK' if code == taal.huidig() else 'BLANK1')
            op.taal = code


class LEERPAD_OT_kies_taal(bpy.types.Operator):
    bl_idname = "leerpad.kies_taal"
    bl_label = "Taal / Language"
    bl_description = "Kies de taal van de uitleg en de knoppen"

    taal: bpy.props.StringProperty()

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    def execute(self, context):
        _motor().kies_taal(self.taal)
        return {'FINISHED'}


class LEERPAD_MT_hoofdstukken(bpy.types.Menu):
    """Alle hoofdstukken in één beeld, per leerfase in kolommen; op een laptop past één lange lijst niet."""
    bl_label = "Hoofdstukken"
    KOLOMMEN = 4

    def draw(self, context):
        m = _motor()
        groepen = []
        for fase in m.leerfasen:
            lessen = [les for les in m.lessen if fase["van"] <= les["nummer"] <= fase["tot"]]
            if lessen:
                groepen.append((fase.get(taal.huidig(), fase["naam"]), lessen))
        per_kolom = (sum(len(lessen) + 1 for _, lessen in groepen) + self.KOLOMMEN - 1) // self.KOLOMMEN
        rij = self.layout.row()
        kolom, gevuld = rij.column(), 0
        for naam, lessen in groepen:
            if gevuld and gevuld + len(lessen) + 1 > per_kolom + 3:  # een leerfase blijft bij elkaar
                kolom, gevuld = rij.column(), 0
            kolom.label(text=naam)
            for les in lessen:
                status = m.voortgang["hoofdstukken"].get(les["id"], {}).get("status")
                icoon = 'RADIOBUT_ON' if les is m.les else 'CHECKMARK' if status == "klaar" else 'BLANK1'
                op = kolom.operator("leerpad.spring_naar", text=f"H{les['nummer']:02d} {les['titel']}", icon=icoon)
                op.hoofdstuk = les["id"]
            gevuld += len(lessen) + 1


def _knop(idname, label, beschrijving, actie):
    """Maak een eenvoudige operator die alleen een functie van de motor aanroept."""
    def execute(self, context):
        getattr(_motor(), actie)()
        ververs()
        return {'FINISHED'}
    return type(f"LEERPAD_OT_{idname}", (bpy.types.Operator,), {
        "bl_idname": f"leerpad.{idname}",
        "bl_label": label,
        "bl_description": beschrijving,
        "description": classmethod(lambda cls, context, properties: T(beschrijving)),
        "execute": execute,
    })


_KNOPPEN = [
    _knop("verder", "Verder", "Ga naar de volgende stap", "verder"),
    _knop("beginbeeld", "Beginbeeld", "Zet het beeld terug zoals het was bij het begin (handig als je verdwaald bent)", "beginbeeld"),
    _knop("hint", "Hint", "Een extra tip voor deze stap", "toon_hint"),
    _knop("herhaal", "Herhaal uitleg", "Laat de uitleg van deze stap nog een keer zien en horen", "herhaal"),
    _knop("reset_stap", "Reset stap", "Zet de scene terug zoals die was bij het begin van deze stap", "reset_stap"),
    _knop("vorig_hoofdstuk", "Vorig hoofdstuk", "Ga terug naar het vorige hoofdstuk; wat je al kon, blijft open", "vorig_hoofdstuk"),
    _knop("demo_overslaan", "Demo overslaan", "Sla de demo over en begin met het hoofdstuk (of druk op Esc)", "demo_overslaan"),
    _knop("bekijk_demo", "Bekijk demo", "Bekijk de demo van dit hoofdstuk nog een keer", "bekijk_demo"),
    _knop("vrij_spelen", "Vrij spelen", "Probeer vrij uit wat je tot nu toe hebt geleerd, zonder opdrachten", "vrij_spelen"),
    _knop("terug_naar_leerpad", "Terug naar leerpad", "Ga verder waar je was", "terug_naar_leerpad"),
    _knop("creatieve_tip", "Geef me een tip", "Kijk wat er al staat en krijg een tip. Dit telt niet mee voor je voortgang", "creatieve_tip"),
    _knop("creatief_verder", "Volgend hoofdstuk", "Ga verder met het volgende hoofdstuk. Je werk wordt bewaard in Afbeeldingen, map Eigen werk", "creatief_verder"),
]


class LEERPAD_OT_ga_naar(bpy.types.Operator):
    bl_idname = "leerpad.ga_naar"
    bl_label = "Ga naar"
    bl_description = "Doe dit stuk nog een keer"

    hoofdstuk: bpy.props.StringProperty()
    stap: bpy.props.StringProperty()

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    def execute(self, context):
        _motor().ga_naar(self.hoofdstuk, self.stap or None)
        ververs()
        return {'FINISHED'}


class LEERPAD_OT_spring_naar(bpy.types.Operator):
    bl_idname = "leerpad.spring_naar"
    bl_label = "Ga naar dit hoofdstuk"
    bl_description = "Ga naar dit hoofdstuk, met precies de knoppen die je daar hoort te kennen. Je voortgang blijft bewaard"

    hoofdstuk: bpy.props.StringProperty()

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    def execute(self, context):
        _motor().spring_naar(self.hoofdstuk)
        ververs()
        return {'FINISHED'}


class LEERPAD_OT_verdieping(bpy.types.Operator):
    bl_idname = "leerpad.verdieping"
    bl_label = "Verdieping"
    bl_description = "Ga dieper op dit onderwerp in. Je voortgang en je scene blijven bewaard, en je kunt altijd terug"

    verdieping: bpy.props.StringProperty()

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    def execute(self, context):
        _motor().start_verdieping(self.verdieping)
        ververs()
        return {'FINISHED'}


class LEERPAD_OT_voortgangskaart(bpy.types.Operator):
    bl_idname = "leerpad.voortgangskaart"
    bl_label = "Voortgangskaart maken"
    bl_description = "Maak een afbeelding van je voortgang om in Canvas in te leveren; de map gaat open"

    @classmethod
    def description(cls, context, properties):
        return T(cls.bl_description)

    def execute(self, context):
        m = _motor()
        if not m.voortgang.get("naam"):
            bpy.ops.leerpad.naam('INVOKE_DEFAULT', daarna_kaart=True)
            return {'FINISHED'}
        pad = m.maak_kaart(open_map=True)
        if pad:
            self.report({'INFO'}, f"Voortgangskaart: {pad}")
        return {'FINISHED'}


class LEERPAD_OT_naam(bpy.types.Operator):
    bl_idname = "leerpad.naam"
    bl_label = f"Welkom bij {NAAM}"
    bl_description = "Je naam voor op de voortgangskaart"

    naam: bpy.props.StringProperty(name="Je naam", description="Komt op je voortgangskaart; wordt alleen op deze laptop bewaard")
    daarna_kaart: bpy.props.BoolProperty(options={'HIDDEN'})

    def invoke(self, context, event):
        # De dialoog blijft open bij een taalknop en tekent zich opnieuw, maar titel en knop liggen vast.
        return context.window_manager.invoke_props_dialog(self, width=420, title=NAAM, confirm_text="OK")

    def draw(self, context):
        layout = self.layout
        layout.label(text=T("Welkom bij {}").format(NAAM))
        rij = layout.row(align=True)  # meteen bij de eerste start kiezen; later kan het via het menu
        for code, naam in taal.TALEN.items():
            rij.operator("leerpad.kies_taal", text=naam, depress=code == taal.huidig()).taal = code
        layout.separator()
        layout.label(text=T("Hoe heet je? Je naam komt op je voortgangskaart."))
        layout.prop(self, "naam", text="")
        layout.separator()
        layout.label(text=T("Je hebt een muis met scrollwiel nodig."), icon='MOUSE_MMB')

    def execute(self, context):
        m = _motor()
        m.voortgang["naam"] = self.naam.strip()
        m.bewaar()
        if self.daarna_kaart and m.voortgang["naam"]:
            m.maak_kaart(open_map=True)
        return {'FINISHED'}


class LEERPAD_OT_demo_esc(bpy.types.Operator):
    """Loopt mee tijdens een demo: Esc slaat de demo over, al het andere gaat gewoon door."""
    bl_idname = "leerpad.demo_esc"
    bl_label = "Demo (Esc = overslaan)"
    bl_options = {'INTERNAL'}

    def invoke(self, context, event):
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        m = _motor()
        if m.modus != "demo":
            return {'FINISHED'}
        if event.type == 'ESC' and event.value == 'PRESS':
            m.demo_overslaan()
            ververs()
            return {'FINISHED'}
        return {'PASS_THROUGH'}


_klassen = (LEERPAD_HT_balk, LEERPAD_MT_verdiepingen, LEERPAD_MT_terugblik, LEERPAD_MT_hoofdstukken, LEERPAD_MT_taal, LEERPAD_MT_export, LEERPAD_OT_kies_taal,
            LEERPAD_MT_feedback, LEERPAD_OT_feedback, LEERPAD_OT_feedback_versturen, LEERPAD_OT_feedback_map,
            LEERPAD_OT_ga_naar, LEERPAD_OT_spring_naar, LEERPAD_OT_verdieping, LEERPAD_OT_voortgangskaart,
            LEERPAD_OT_naam, LEERPAD_OT_demo_esc, *_KNOPPEN)


def vraag_naam(window):
    with bpy.context.temp_override(window=window, screen=window.screen):
        bpy.ops.leerpad.naam('INVOKE_DEFAULT')


def start_demo_esc(window):
    from ..engine.onthulling import viewport
    area, region, _ = viewport(window)
    if area is None:
        return
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        bpy.ops.leerpad.demo_esc('INVOKE_DEFAULT')


def ververs():
    """Laat de Topbar opnieuw tekenen.

    De Topbar is een 'globaal' gebied en zit niet in `screen.areas`, dus `tag_redraw()` kan
    niet. Hij luistert wel naar workspace-meldingen (`NC_WORKSPACE`); een workspace-eigenschap
    op dezelfde waarde zetten stuurt die melding zonder iets te veranderen (PoC).
    """
    for window in bpy.context.window_manager.windows:
        workspace = window.workspace
        workspace.use_pin_scene = workspace.use_pin_scene


def register():
    global _topbar_origineel
    _topbar_origineel = bpy.types.TOPBAR_HT_upper_bar
    bpy.utils.unregister_class(_topbar_origineel)
    for cls in _klassen:
        bpy.utils.register_class(cls)


def unregister():
    global _topbar_origineel
    for cls in reversed(_klassen):
        bpy.utils.unregister_class(cls)
    if _topbar_origineel is not None:
        bpy.utils.register_class(_topbar_origineel)
        _topbar_origineel = None
