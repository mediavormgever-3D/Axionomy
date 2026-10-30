# 00 – Bronanalyse

*Fase 0, opgesteld 30-10-2026. Alleen gelezen, niets gewijzigd in `source files/`.*

Zekerheidslabels: **[Zeker]** = direct in de broncode of op schijf gezien (met vindplaats).
**[Waarschijnlijk]** = volgt logisch uit de code of uit bekend Blender-gedrag, maar is nog niet in een draaiende Blender 5.2 getest.
**[Giswerk]** = aanname, moet getest of nagevraagd worden.

---

## 1. Samenvatting in vijf regels

1. De map heet **`source files`** (niet `source code`). Er staan twee dingen in: `blender-5.2.0/` (de broncode) en `packages/` (broncode van de bibliotheken waar Blender op leunt). **[Zeker]**
2. Het is **Blender 5.2.0 LTS**, een volledige release-bronboom zonder git-geschiedenis. **[Zeker]**
3. Er is **geen build** en er is op deze pc **geen compiler** om er een te maken. **[Zeker]**
4. Advies: gebruik een **officiële portable Windows-build uit de 5.2 LTS-reeks**, ongewijzigd. Tijdens dit onderzoek verscheen in de projectmap **`blender-5.2.3-windows-x64/`**: dat is precies zo'n build, alleen een paar patchversies nieuwer dan de bron (zie §3b). De broncode gebruiken we als naslag (welke Python-API bestaat echt).
5. Alles wat het leerpakket nodig heeft om de interface stap voor stap te onthullen, lijkt **met Python** te kunnen. Er is één harde grens (de bovenbalk, zie §5.2), maar daar is een goede Python-oplossing voor. **Een eigen build is op dit moment niet nodig.** **[Waarschijnlijk]**: dit moet de proof of concept bevestigen.

---

## 2. Welke versie en wat voor bronboom?

| Vraag | Bevinding | Bron | Zekerheid |
|---|---|---|---|
| Versie | `BLENDER_VERSION 502`, `PATCH 0`, `CYCLE release`, `SUFFIX LTS` → **5.2.0 LTS** | `source/blender/blenkernel/BKE_blender_version.h:23-29` | [Zeker] |
| Bestandsformaat | `BLENDER_FILE_SUBVERSION 44`; leest bestanden vanaf 4.5-subversie 85 | idem `:33-43` | [Zeker] |
| Git-checkout? | Nee, geen `.git`. Dit is een release-tarball. | mapinhoud | [Zeker] |
| Volledige bronboom? | Ja: `build_files/`, `source/`, `intern/`, `extern/`, `scripts/`, `release/`, `doc/`, `tests/`, `CMakeLists.txt`, `make.bat` | mapinhoud | [Zeker] |
| `release/scripts`? | Bestaat niet meer: sinds Blender 4.x staan de Python-scripts in **`scripts/`** op het hoogste niveau (`startup/bl_ui`, `modules`, `addons_core`, `presets`, ...) | mapinhoud | [Zeker] |
| Voorgecompileerde bibliotheken | **Ontbreken.** `lib/` bevat alleen `.clang-format`. Windows verwacht `lib/windows_x64`. | `lib/`, `build_files/windows/check_libraries.cmd:4` | [Zeker] |
| `packages/` | 115 bron-archieven van afhankelijkheden (Python 3.13.13, OpenImageIO, USD, LLVM, FFmpeg, ...), samen 1,58 GB. Dit is de invoer voor `build_files/build_environment` (alle bibliotheken zelf bouwen). | `packages/`, `build_files/build_environment/cmake/versions.cmake` | [Zeker] |
| Python-versie in Blender 5.2 | **Python 3.13** | `versions.cmake:381-383` | [Zeker] voor de bouwomgeving, [Waarschijnlijk] voor de officiële binary |
| Meegeleverde Python-pakketten | numpy 2.3, requests, certifi, idna, urllib3, charset-normalizer, cython, zstandard, autopep8, pycodestyle. **Géén PyYAML, géén jsonschema.** | `versions.cmake:449-499` | [Zeker] dat ze niet in de bouwlijst staan |
| Omvang bronboom | 0,29 GB | gemeten | [Zeker] |

Op het bureaublad staat ook een lege map `blender-with-libraries-5.2.0`. Ik vermoed dat de inhoud daarvandaan naar `source files/` is verplaatst. **[Giswerk]**

---

## 3. Is er een build? Wat staat er op deze pc?

| Onderdeel | Bevinding | Zekerheid |
|---|---|---|
| Build van 5.2.0 | Geen build-map, geen `blender.exe` voor 5.2 | [Zeker] |
| Geïnstalleerde Blender | **4.5** en **5.0** in `C:\Program Files\Blender Foundation\` (MSI-installaties; de MSI's staan in Downloads). Geen 5.2. | [Zeker] |
| Compiler | `C:\Program Files\Microsoft Visual Studio\18` is **leeg**: geen MSVC. `cl` en `cmake` niet gevonden. | [Zeker] |
| Overige tools | Python 3.12 (los), Git; geen `gh`, `ffmpeg`, `uv` | [Zeker] |
| Vrije schijfruimte | ca. 594 GB op C: | [Zeker] |

### Wat een eigen build zou kosten (alleen ter informatie, **niet** mijn advies)

- Visual Studio 2022 met C++-workload en CMake installeren (adminrechten nodig). **[Zeker]**
- Bibliotheken: óf de voorgecompileerde `lib/windows_x64` ophalen (enkele GB via git-LFS van projects.blender.org), óf alles uit `packages/` zelf bouwen. Dat laatste duurt naar mijn inschatting **vele uren** (LLVM, USD, OpenImageIO, oneAPI). **[Giswerk]**: niet gemeten.
- Blender zelf compileren: op een snelle werkplek ongeveer 30 tot 90 minuten per volledige build. **[Giswerk]**
- Onderhoud: elke Blender-update betekent je wijzigingen opnieuw toepassen, opnieuw bouwen en opnieuw testen. Daarnaast verschuift de GPL-plicht: bij een **gewijzigde** binary moet je de **gewijzigde** broncode meeleveren of aanbieden. **[Zeker]** wat de GPL betreft, **[Giswerk]** wat de uren betreft.

**Conclusie:** geen eigen build. Gebruik een officiële portable build uit de 5.2 LTS-reeks. Zie besluit D-02 in `DECISIONS.md`.

---

## 3b. Aanvulling: portable Blender 5.2.3 in de projectmap

Om 12:19 verscheen `blender-5.2.3-windows-x64/` in de projectroot (0,88 GB, uitgepakte officiële zip, nog geen `portable/`-map). Ik heb die build **alleen headless** gestart, met een tijdelijke gebruikersmap buiten het project (`BLENDER_USER_RESOURCES`). Er is niets naar het project of naar de Blender-instellingen van de pc geschreven. Het testscript stond in mijn eigen scratchpad.

| Controle | Resultaat | Zekerheid |
|---|---|---|
| Versie | `5.2.3 LTS release`, hash `e13b728c6880`, gebouwd 2026-10-22 | [Zeker] |
| Python | 3.13.13 | [Zeker] |
| Modules `aud`, `gpu`, `blf`, `numpy` | aanwezig | [Zeker] |
| Modules `yaml`, `jsonschema` | **afwezig** | [Zeker] |
| `BLENDER_USER_RESOURCES` | wordt gevolgd (gebruikersmap = de tijdelijke map) | [Zeker] |
| `Screen.show_statusbar`, `SpaceProperties.show_properties_*`, `SpaceView3D.show_gizmo_object_translate`, `View3DOverlay.show_axis_z` | bestaan; `show_axis_z` staat standaard **uit** | [Zeker] |
| `PreferencesApps` | `show_corner_split`, `show_edge_resize`, `show_regions_visibility_toggle` | [Zeker] |
| `Window.modal_operators` | bestaat. Daarmee zien we bijvoorbeeld dat een verplaatsing loopt en weer stopt, wat helpt bij het detecteren van *annuleren*. | [Zeker] dat hij bestaat |
| Klassen `TOPBAR_HT_upper_bar`, `VIEW3D_HT_header`, `VIEW3D_PT_tools_active`, `STATUSBAR_HT_header` | bestaan | [Zeker] |
| Handlers | o.a. `depsgraph_update_post`, `undo_post`, `redo_post`, `load_post`, `exit_pre`, `animation_playback_pre/post` | [Zeker] |
| Keymaps in headless-modus | Slechts 12 items en geen `wm.search_menu`: **in `-b` bouwt Blender de keymaps niet op.** De sneltoets-audit moet dus met een venster draaien. | [Zeker] |

**Versieverschil 5.2.0 (bron) ↔ 5.2.3 (binary).** Patchreleases binnen een LTS-reeks bevatten alleen bugfixes, dus de Python-API is vrijwel zeker gelijk **[Waarschijnlijk]**. De controles hierboven zijn bovendien op 5.2.3 zelf gedaan. Voor de GPL-bronvermelding moet het pakket wel naar de broncode van **5.2.3** verwijzen, niet naar deze 5.2.0-map. **[Zeker]**: de bron moet bij de geleverde binary horen.

---

## 4. Portable en geïsoleerd draaien (zonder adminrechten)

Uit `source/blender/blenkernel/intern/appdir.cc` blijkt hoe Blender bepaalt waar de gebruikersinstellingen staan:

| Mechanisme | Wat het doet | Bron | Zekerheid |
|---|---|---|---|
| `BLENDER_USER_RESOURCES` | Eén omgevingsvariabele die de **hele** gebruikersmap verlegt (config, scripts, extensions, datafiles). Wint van alles. | `appdir.cc:505-508` | [Zeker] |
| Map `portable/` naast `blender.exe` | Als die bestaat, gebruikt Blender die als gebruikersmap (vervanger van de oude `config`-map). | `appdir.cc:509-511` | [Zeker] |
| `BLENDER_USER_CONFIG`, `_SCRIPTS`, `_EXTENSIONS`, `_DATAFILES` | Verlegt elk onderdeel apart | `appdir.cc:656-805` | [Zeker] |
| `BLENDER_SYSTEM_SCRIPTS` | Extra script-map(pen). Blender zoekt daarin óók naar **app-templates** (`startup/bl_app_templates_system/`). | `appdir.cc:1108`, `scripts/modules/bpy/utils/__init__.py:539-543` | [Zeker] |
| `--app-template NAAM` | Start Blender met een eigen *app-template*: eigen `startup.blend`, eigen `__init__.py` met `register()`, eigen (deel)voorkeuren. Blender levert er zelf vijf mee (2D_Animation, Sculpting, ...). | `scripts/startup/bl_app_templates_system/`, `scripts/modules/bl_app_template_utils.py` | [Zeker] |
| Voorkeuren van een app-template | Een `userpref.blend` in de template overschrijft o.a. thema's, add-ons, **keymaps**, keyconfig, gizmo-vlaggen, **app-vlaggen**, UI-schaal, opslagprompt en splash. | `windowmanager/intern/wm_files.cc:1466-1499`, `blenkernel/intern/blender.cc:438-457` | [Zeker] |
| Voorkeuren niet opslaan | `Preferences.use_preferences_save = False` | `rna_userdef.cc:7942` | [Zeker] |

**Gevolg voor het ontwerp [Waarschijnlijk]:** `Start.bat` zet `BLENDER_USER_RESOURCES` naar een eigen map van de student (bijv. `%APPDATA%\<pakketnaam>\blender`) en `BLENDER_SYSTEM_SCRIPTS` naar de pakketmap, en start daarna `blender.exe --app-template <pakketnaam>`. Daarmee raakt het pakket de normale Blender-instellingen van de pc niet aan, en andersom. Er is geen registry en geen admin nodig.

---

## 5. Interface-onthulling: wat kan met Python?

### 5.1 Overzicht

| Wat we willen verbergen of vrijgeven | Python-mechanisme | Bron | Zekerheid |
|---|---|---|---|
| Header, Toolbar (T), Sidebar (N), Tool Settings, "Adjust Last Operation", Asset Shelf per editor | `space.show_region_header`, `show_region_toolbar`, `show_region_ui`, `show_region_tool_header`, `show_region_hud`, `show_region_asset_shelf` | `makesrna/intern/rna_space.cc:4057-4118` | [Zeker] dat ze bestaan |
| Gizmo's (navigatie rechtsboven, verplaats-/draai-/schaalpijlen, lamp, camera) | `space.show_gizmo`, `show_gizmo_navigate`, `show_gizmo_object_translate/rotate/scale`, ... | `rna_space.cc:5753-5830` | [Zeker] |
| Grid, assen X/Y/Z, 3D-cursor, statistieken, tekst in beeld | `space.overlay.show_floor`, `show_axis_x/y/z`, `show_cursor`, `show_stats`, `show_text`, ... | `rna_space.cc` (overlay) | [Zeker] |
| Statusbalk onderin | `screen.show_statusbar = False` (klapt in tot 1 pixel) | `rna_screen.cc:750`, `editors/screen/screen_edit.cc:1291-1305` | [Zeker] |
| Menu's in een editor-header | `area.show_menus` (per editor, niet per scherm) en: alle menu's zijn Python-klassen in `scripts/startup/bl_ui/`, waarvan je de `draw()` kunt vervangen | `rna_screen.cc:481` (struct `Area`), `scripts/startup/bl_ui/` | [Zeker] |
| Panels (Properties, Sidebar) | Python-klassen: vervangen, uitbreiden of uitschrijven | `scripts/startup/bl_ui/` | [Zeker] |
| **Tabs van de Properties-editor** | `SpaceProperties.show_properties_object`, `_modifiers`, `_material`, `_render`, ... (20 filters) | `rna_space.cc:6115-6149`, `editors/space_buttons/space_buttons.cc:201-255` | [Zeker] |
| Gereedschappen in de Toolbar (Move, Rotate, ...) | Gereedschapsdefinities zijn Python (`VIEW3D_PT_tools_active._tools`, `tools_from_context`) | `scripts/startup/bl_ui/space_toolsystem_toolbar.py:3670-3792` | [Waarschijnlijk] dat filteren netjes werkt |
| Editors splitsen/samenvoegen via hoeken, randen verslepen, pijltjes om regio's te tonen | `preferences.apps.show_corner_split`, `show_edge_resize`, `show_regions_visibility_toggle` (speciaal bedoeld voor app-templates) | `makesrna/intern/rna_userdef.cc:7582-7602` | [Zeker] dat ze bestaan |
| **Sneltoetsen** (incl. F3 en spatie = `wm.search_menu`, Ctrl+, = voorkeuren) | Elk keymap-item heeft `active` (aan/uit). Een whitelist zet alles uit wat niet ontgrendeld is. | `makesrna/intern/rna_wm.cc:3399-3401`, `scripts/presets/keyconfig/keymap_data/blender_default.py:713, 775, 885` | [Zeker] dat het kan; [Waarschijnlijk] dat het waterdicht is |
| Layout (welke editors, hoe groot) | `startup.blend` van de app-template + `bpy.ops.screen.area_split`/`area_join`, `area.type` | Blender-API | [Zeker] |

### 5.2 Waar Python tegen een grens loopt

**1. De bovenbalk (Topbar: File, Edit, Render, Window, Help en de workspace-tabs).** **[Zeker]**
Blender maakt die balk altijd aan in het hoofdvenster (`screen_edit.cc:1324-1337`, `wm_window.cc:3213-3224`). Er is **geen eigenschap** om hem uit te zetten, zoals bij de statusbalk wel kan. Hij verdwijnt alleen in de modus *Toggle Fullscreen Area* (`screen.screen_full_area(use_hide_panels=True)`, `screen_edit.cc:1650-1654`). Die modus kan echter maar één editor tegelijk tonen, en dat wordt een probleem zodra de Outliner en Properties erbij komen.

**Python-oplossing [Waarschijnlijk]:** de inhoud van de bovenbalk is een Python-klasse (`TOPBAR_HT_upper_bar` in `scripts/startup/bl_ui/space_topbar.py`). Die vervangen we door **onze eigen leerpadbalk**: hoofdstuktitel, voortgang en de knoppen *Herhaal uitleg*, *Hint*, *Reset stap* en *Vorig hoofdstuk*. Blenders eigen menu's komen pas terug als het leerpad ze ontgrendelt. Zo is de bovenbalk geen weggestopte Blender-interface meer, maar de vaste plek van het leerpad zelf. Dat moet je goedkeuren (zie vraag 2 in `PLAN.md`).

**2. Operators "dichtzetten".** **[Zeker]**
Vanuit Python kun je een C-operator (bijv. `object.delete`) niet verbieden. Je kunt alleen de **ingangen** dichtzetten: sneltoetsen, menu's, knoppen, gereedschappen en het F3-zoekmenu. Dat is de whitelist-aanpak (alles uit, tenzij ontgrendeld). Het restrisico zit in ingangen die in C getekend worden, zoals het rechtermuismenu op een header (`space_buttons.cc:195-199`) en slepen-en-neerzetten van bestanden. Die vangen we af door headers verborgen te houden en door de motor elke stap te laten controleren of de scene nog klopt (het vangnet).

**3. Een specifieke knop aanwijzen.** **[Waarschijnlijk]**
Python kan de schermpositie van een Blender-knop niet opvragen. Twee alternatieven:
- (a) Omdat we de `draw()` van de betreffende header, menu of panel toch al vervangen, tekenen we het nieuwe element met `alert=True` (rood oplichten), eventueel met een eigen label ernaast.
- (b) We tekenen een pijl of rand in de juiste regio met `draw_handler_add` + `gpu` + `blf`. Een regio (Toolbar, Header) heeft wél een bekende positie en grootte.

Voor dingen ín de 3D-ruimte (een as, de oorsprong, een vertex) kan het nauwkeurig: tekenen in 3D met `POST_VIEW`.

### 5.3 Detectie: heeft de student het echt gedaan?

| Mechanisme | Gebruik | Bron | Zekerheid |
|---|---|---|---|
| `bpy.app.handlers.depsgraph_update_post` | Na elke wijziging in de scene | `python/intern/bpy_app_handlers.cc:137` | [Zeker] |
| `undo_post`, `redo_post` | Student gebruikt Ctrl+Z: de motor controleert de scene opnieuw | `bpy_app_handlers.cc:132-134` | [Zeker] |
| `load_post`, `load_factory_startup_post` | Herstel na het laden van een bestand | `bpy_app_handlers.cc:121, 142` | [Zeker] |
| `bpy.app.timers` | Periodieke controle (bijv. 5× per seconde) van predicaten zoals "kijkrichting veranderd" (de camera van de viewport is geen scene-data, dus de depsgraph meldt dat niet) | Blender-API | [Zeker] |
| `WindowManager.operators` | De laatst uitgevoerde operators (bijv. `TRANSFORM_OT_translate`) | Blender-API | [Waarschijnlijk] bruikbaar als extra signaal |
| `bpy.msgbus` | **Niet bruikbaar** voor verplaatsen in de viewport: de documentatie zegt letterlijk dat *"Moving objects in the 3D Viewport"* geen melding geeft | `doc/python_api/examples/bpy.msgbus.1.py:17` | [Zeker] |

Er is **geen** algemene Python-hook "operator is uitgevoerd". **[Zeker]** (niet in de lijst van handlers). Daarom: **toestand controleren in plaats van knoppen tellen.** Dat is ook robuuster: het maakt niet uit of de student G, de gizmo of het Move-gereedschap gebruikt; de kubus staat ergens anders, dus de stap is gelukt.

### 5.4 Overige benodigdheden

| Behoefte | Mechanisme | Zekerheid |
|---|---|---|
| Stem afspelen, offline | Module `aud` (Audaspace), bron in `extern/audaspace/bindings/python` | [Zeker] aanwezig in 5.2.3 (§3b); afspelen van `.ogg` nog niet getest |
| Ondertitels, pijlen en highlights tekenen | `SpaceView3D.draw_handler_add` + modules `gpu` en `blf` (`source/blender/python/gpu`) | [Zeker] |
| Automatische screenshots voor tests | Operator `screen.screenshot` (`editors/screen/screendump.cc:260`) | [Zeker] dat hij bestaat, [Giswerk] dat hij werkt vanuit een testscript |
| Lesbestanden in YAML lezen | **Niet** standaard aanwezig (geen PyYAML) → zelf meeleveren (pure-Python) of omzetten naar JSON | [Zeker] dat het ontbreekt |

---

## 6. Licentie en merk

- Blender valt als geheel onder **GPL-3.0** (`README.md`, `COPYING`); de licenties van de onderdelen staan in `release/license/`. **[Zeker]**
- Ongewijzigde officiële binary doorgeven: licentiemap en `copyright.txt` meeleveren, en vermelden waar de bron van **precies die versie** staat (download.blender.org). **[Waarschijnlijk]**: geen juridisch advies.
- Onze Python-code gebruikt de `bpy`-API. Blender stelt dat zulke add-ons GPL-compatibel moeten zijn, dus maken we de **lesmotor GPL-3.0-or-later**. Lesteksten, audio en afbeeldingen zijn geen code en mogen een eigen licentie krijgen (bijv. CC BY-SA of "alle rechten voorbehouden, school"). **[Waarschijnlijk]**
- **Merk:** "Blender" en het logo zijn merken van de Blender Foundation. Een formulering als "leerpakket vóór Blender" mag waarschijnlijk wel; het Blender-logo gebruiken als ons eigen productlogo mag niet. Het pakket krijgt daarom een eigen naam en een eigen pictogram. **[Waarschijnlijk]**

---

## 7. Wat ik (nog) niet heb kunnen verifiëren

- Blender 5.2.3 is alleen **headless** gestart (§3b), nog niet met een venster. Alles met [Zeker] gaat over het **bestaan** van een mechanisme, niet over hoe het in de praktijk werkt.
- Of de app-voorkeuren, de keymap-whitelist en het vervangen van de bovenbalk samen echt een "lege viewport" opleveren zonder sluiproutes. Dat is precies de **proof of concept** van Fase 0 (stap 0.3 in `PLAN.md`).
- Of `aud` `.ogg`-bestanden ook echt **afspeelt** via de geluidskaart van een studentenlaptop. Inlezen werkt: `aud.Sound()` leest Ogg Vorbis met de juiste samplerate en lengte **[Zeker]**, zie `docs/02-stemtest.md`.
- Of AppLocker of antivirus op het schooldomein `blender.exe` vanaf de gekozen uitrollocatie toelaat.
