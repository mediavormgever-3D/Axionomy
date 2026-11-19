# CHANGELOG

Opbouw volgens [Keep a Changelog](https://keepachangelog.com/nl/1.1.0/). Nummering volgens D-77: kleine update 0.1.x, grotere update 0.x.0, de eerste echte release 1.0.0 alleen met akkoord van Kevin.

## [Onuitgebracht]

## [0.4.1] – 19-11-2026 – Zip voor de Comic Con-stand

### Toegevoegd
- `tools/zip/Maak-ComicConZip.bat` (`maak_zip.py --comiccon`) maakt `dist/Axionomy-ComicCon-<versie>.zip` voor de standcomputer (D-89): Blender, de Comic Con-editie en een eigen LEESMIJ, zonder lesmotor en lessen.
- `comiccon/tests/Meet-Tijden.bat`: meet met één dubbelklik de wachttijd na Render in alle vijf scènes, met volle render.

### Gewijzigd
- `Start-ComicCon.bat` zegt vijf scènes in plaats van drie (alleen het commentaar).

## [0.4.0] – 19-11-2026 – Comic Con: vijf scènes

### Toegevoegd
- Comic Con-scène **Slopen** (D-85): je naam als muur van ± 500 blokken, elk een Rigid Body. Vier wapens (sloopkogel, kanonskogel, meteoriet, bowlingbal), Snelheid, Scale, een explosie (Force Field), Bounciness en Friction, Gravity per planeet en slow motion (Speed van de Rigid Body World).
- Comic Con-scène **Desintegreren** (D-86): je naam valt uiteen met de Explode-modifier; een Blend-texture met Influence ▸ Time bepaalt de richting. Force Fields: Wind, Vortex, Turbulence en een zwart gat. Number, materiaal en gloed.
- Comic Con-scène **Groeien** (D-87): je naam groeit op uit blokjes, munten, kristallen, bloemen of donuts, met Geometry Nodes (Distribute Points on Faces, Instance on Points). Density, Scale, Random Rotation, Random Scale, Seed en een golf.
- Comic Con-scène **Vuur** (D-88): je naam in vlammen met Mantaflow. Kampvuur, blauw, groen of paars vuur; Fuel, Vorticity en wind.
- Scenariotests `gui_slopen.py`, `gui_desintegreren.py`, `gui_groeien.py` en `gui_vuur.py`. `instellingen.VUUR_RESOLUTIE`.

### Gewijzigd
- De Comic Con heeft vijf scènes; de bezoeker kiest zelf (D-84). Teksten zeggen niet meer 'drie scènes'.
- `render.py` rekent een Rigid Body World mee in de bake, en Mantaflow frame voor frame.
- Volgende bezoeker ruimt ook collecties op.
- De Comic Con-tests sluiten de filmspeler ook op Windows (`gui_hulp.sluit_speler`); `pkill` bestaat alleen op Linux.

### Verwijderd
- De scènes Comic en Film (D-82 vervallen) en het font Luckiest Guy (D-83).

## [0.3.0] – 6-11-2026 – Comic Con-editie

### Toegevoegd
- Comic Con-editie (D-79): `Start-ComicCon.bat` start een uitgeklede Blender met drie begeleide scènes rond de naam van de bezoeker. *Opblazen*: de naam als ballon met echte Cloth-physics (Pressure, Gravity, Vertex Mass, Tension, Air Viscosity), een materiaalmenu en confetti op het hoogtepunt (D-80). *Comic*: toon shading, een zwarte lijn (Solidify) en een POW!. *Film*: genre, camerabeweging, Key Light en mist (D-82). Render levert een plaatje en een filmpje in `Afbeeldingen\Axionomy\Comic Con` (D-81). Uitleg in `docs/11-comic-con.md`.
- Scenariotests `comiccon/tests/gui_opblazen.py`, `gui_comic_film.py` en `gui_naam.py`, met `draai_gui.ps1` (Windows) en `draai_gui.sh` (Linux).
- Fonts Titan One, Luckiest Guy en Anton (D-83).

## [0.2.0] – 5-11-2026 – Feedback in de testversie

### Toegevoegd
- Testversie met de knop **Feedback** (D-78). Een tester kiest *Opmerking maken*, kiest wat voor opmerking het is (Iets werkt niet, Onduidelijk, Idee, Anders) en typt een zin. Hoofdstuk, stap, de controle van de stap, de objecten in de scene en een schermafdruk van het moment van klikken gaan vanzelf mee. *Feedback versturen* maakt er één zip van in `Afbeeldingen\Axionomy\Feedback` en opent die map. Geen internet; de voortgang verandert niet.
- `tools\zip\Maak-Testzip.bat` (`maak_zip.py --test`): `dist\Axionomy-<versie>-test.zip`, met `testversie.txt`. Alleen daarin staat de knop; de gewone zip voor studenten heeft hem niet.
- `tools/testfeedback/lees_feedback.py`: zet feedback-zips om in één overzicht in Markdown, gesorteerd op hoofdstuk en stap.
- Scenariotest `gui_testfeedback.py` (echte dialoog, annuleren, versturen) en een headless test.

## [0.1.1] – 5-11-2026 – Eerste testronde verwerkt

Uit de issues van de eerste tester op GitHub.

### Gewijzigd
- De ondertitel toont wat de student moet doen (de hoe-zinnen) in geel, zodat de handeling opvalt tussen de uitleg (#3).
- Orientatie en pivot staan in de header in het midden, zoals in Blender, en niet meer direct naast de modusknoppen (#9).
- Een min vóór een getal staat in de ondertitel als teken (`X -3`), zoals de student het typt; de stem zegt het voluit (#11). H11, H19 en H41.
- De hint van de H03-eindopdracht herhaalt Pan (Shift en middelste muisknop), voor als het spookvak buiten beeld staat (#4).
- README begint met spelen of testen vanuit de zip; verder bouwen staat daaronder, apart (#1).

## [0.1.0] – 5-11-2026 – Startpunt Axionomy

Nieuwe nummering (D-77). De stand op 5 november: alle 60 hoofdstukken in het Nederlands en het Engels, plus wat hieronder staat.

### Toegevoegd
- Verder bouwen op een andere machine (D-75): `Zet-Op.bat` haalt Blender en het AI-pakket op, controleert ze met SHA-256 en test de motor. `CLAUDE.md` bevat de werkafspraken, `docs/10-verder-bouwen.md` wat waar staat.
- Verdieping per onderwerp, als proef in H17, H26 en H41 (D-74): 11 korte stukken over meer gereedschap, workflows, best practices en inspiratie, in twee talen. Een vaste knop in de balk; de student kan altijd terug naar dezelfde plek, en het telt niet mee voor de voortgang. `docs/07-verdieping.md` beschrijft de opzet. Scenariotest `gui_verdieping.py`.
- Creatieve opdracht aan het eind van elk hoofdstuk, in twee talen (D-70): zelf iets maken en om een tip vragen. Alleen formatief: het hoofdstuk is al af, de student kan altijd verder en er gaat niets naar de voortgang. Het werk wordt bewaard in Afbeeldingen\Axionomy\Eigen werk.
- Optioneel AI-pakket (D-71, D-73): een klein lokaal model kijkt mee en beantwoordt vaste ja/nee-vragen; de tips schreef een mens. Geen internet en geen admin nodig; zonder pakket krijgt de student vragen om zelf te kijken. `Meet-snelheid.bat` meet de snelheid op een laptop.
- Creatieve opdrachten voor H57 tot en met H60. Alle tips nagelopen tegen wat de student in dat hoofdstuk al kent; onder meer H17 (een kubus heeft maar één vlak aan de onderkant), H18 (Alt-klik komt pas in H36), H21 (geen Overlays-menu), H34 en H35 (geen Shader Editor) en H56.
- `tools/feedback`: testset, meetscripts en trainscripts (D-72). `docs/06-creatieve-opdracht.md` beschrijft de opzet. Scenariotest `gui_creatief.py`.

### Gewijzigd
- Versienummer opnieuw vanaf 0.1.0 (D-77). De versies van vóór 5 november staan hieronder als oude nummering.
- De naam is nu Axionomy, overal (D-76): app-template `Axionomy`, gebruikersmap `%APPDATA%\Axionomy`, beelden in `Afbeeldingen\Axionomy`, zip `Axionomy-<versie>.zip`, repo `mediavormgever-3D/Axionomy`. Voortgang uit 1.0.0 komt niet mee.

---

# Eerdere nummering (30-10 tot 5-11-2026)

Deze versies zijn gebouwd vóór de nieuwe nummering (D-77). Hun nummers zijn vervallen en staan hier met het voorvoegsel `oud-`, zodat ze niet botsen met nieuwe versies.

## [oud-1.0.0] – 3-11-2026 – Alle 60 hoofdstukken

### Toegevoegd
- Studentenhandleiding (NL en EN), docentenhandleiding, testprotocol voor studentlaptops en een tweetalige LEESMIJ in de zip (`docs/07`, `08`, `09`).
- `tools/zip/maak_zip.py --schoon`: de zip uit de laatste commit, zodat onaf werk uit de werkmap niet meegaat. `tools/zip/publiceer_release.ps1`: de zip als bijlage bij een GitHub Release.
- Volledige regressie vanuit de uitgepakte zip: 19 runs, **1033 controles, 0 fouten** [Zeker]. Zip 1.0.0 (gebouwd onder de vorige naam), 414 MB, gebouwd uit commit ad87654, met H01–H60, zonder AI-pakket en zonder verdieping (D-74).

### Nog niet
Gesproken uitleg, een speelronde met studenten, snelheid op studentlaptops, een echte microfoon op de inspreeksite, macOS.

## [oud-0.6.0] – 3-11-2026 – Blok G: alle 60 hoofdstukken

### Toegevoegd
- Bouwfase 3, blok G (leerfase 11, afwerking): H57 *Eevee en Cycles* (Render-tab, Render Engine, Max Samples, vergelijken), H58 *Compositing* (Compositor, Glare, Threshold, Bright/Contrast), H59 *Video Editor* (clips toevoegen, schuiven, knippen met K, weghalen met X, video met Ctrl+F12), H60 *Exporteren* (knop Export met glTF, FBX en OBJ; eindwerk). In het Nederlands en het Engels. Daarmee zijn alle 60 hoofdstukken er.
- Motor: Compositor en Video Editor als editors; knop Export in de leerpadbalk; predicaten `strips`, `strips_op_rij`; hoofdstukveld `compositor`; materiaalveld `gloed`.
- `tools/textures/maak_clips.py`: twee zelf gerenderde videoclips voor H59.
- Scenariotest H57–H60 (64 controles), met echte renders in Eevee en Cycles en een echte video.

### Gewijzigd
- Bij elk hoofdstuk staat de engine weer op Eevee, en Cycles begint met hooguit 128 samples en een minuut per beeld (D-67).

## [oud-0.5.4] – 3-11-2026 – Blok F: simulaties

### Toegevoegd
- Bouwfase 3, blok F (leerfase 10): H53 *Rigid Body* (Active, Passive, afspelen en terug met Shift+pijl links; een toren die instort), H54 *Cloth* (Cloth en Collision; een kleed over twee voorwerpen), H55 *Particles* (Number, Normal, Lifetime, Render As; een fontein), H56 *Vloeistof en rook* (Quick Smoke, Quick Liquid, domain, Resolution Divisions). In het Nederlands en het Engels.
- Motor: Physics- en Particles-tab; rechtsklikmenu met Quick Smoke en Quick Liquid; predicaten `rigid_body`, `hoogte`, `simulatie_vervormd`, `mesh_hoogste`, `deeltjes_ver`; beginscene `doek` en `botsing`.
- Scenariotest H53–H56 (53 controles): de simulaties lopen echt en de uitkomst wordt gemeten aan wat Blender tekent.

### Gewijzigd
- Een nieuwe scene stopt nu het afspelen en gooit de vorige simulatie weg, zodat de volgende op frame 1 begint. Losse node groups, curves en particle-instellingen worden opgeruimd, dus een nieuw schema heet weer gewoon *Geometry Nodes*.

## [oud-0.5.3] – 3-11-2026 – Blok E: procedureel

### Toegevoegd
- Bouwfase 3, blok E (leerfase 9): H50 *Geometry Nodes* (modifier, New, nodes op de lijn zetten, Transform Geometry, Subdivision Surface, Set Shade Smooth), H51 *Instances* (Distribute Points on Faces, Instance on Points, Cone, Join Geometry, Object Info), H52 *Shader nodes verdiept* (Bump, normal map, Non-Color). In het Nederlands en het Engels.
- Motor: Geometry Node Editor; het Add-menu kijkt welke soort node-editor open is (`boom`); controles op de nodes van een modifier (`boom: geometrie`); predicaten `node_invoer`, `instances`, `afbeelding_non_color`; demo-hulp `relief`.
- `tegels-normal.png` en `tiles-normal.png`, zelf gegenereerd bij de tegels van H32.
- Scenariotest H50–H52 (44 controles).

## [oud-0.5.2] – 3-11-2026 – Blok D: geavanceerd modelleren

### Toegevoegd
- Bouwfase 3, blok D (leerfase 8): H45 *Sculpting* (kwast, F, Ctrl, Shift, Shift+spatie), H46 *Retopologie* (statistieken, Decimate, Remesh, Apply; bewust vereenvoudigd, zie D-65), H47 *Curves* (Bezier, G en E op punten, Bevel Depth), H48 *Boolean* (mes kiezen en verbergen, Difference, Intersect), H49 *Hard-surface* (Bevel-modifier, Shade Smooth, Weighted Normal; fase-project). In het Nederlands en het Engels.
- Motor: Sculpt Mode-knop, predicaten `klei_richting`, `kwast_grootte_veranderd`, `kwast_anders`, `vlakken`, `curve_punten`, `curve_vervormd`, `curve_dikte`, `boolean_met`; beginscene `klei`; stapveld `scene_erbij`; demo-hulpen `boetseer`, `modifier`, `curve`, `dikte`, `verberg`.
- Scenariotest H45–H49 (68 controles); headless test voor de nieuwe predicaten (31 tests).

### Gerepareerd
- In Sculpt Mode blijft de kwast nu werken (D-64) en staan de object-pijlen niet meer in de weg. De kwastenbalk van Blender legt zich niet meer over de ondertitels.

## [oud-0.5.1] – 3-11-2026 – Blok C: animatie en rigging

### Toegevoegd
- Bouwfase 3, blok C (leerfase 7, animatie): H38 *Tijd in frames* (Output-tab, End, Frame Rate), H39 *Keyframes verdiept* (draaiing en grootte, slepen in de Timeline, Alt+I), H40 *De Graph Editor* (Bezier, Linear, Constant), H41 *De stuiterbal* (Vector-handles, squash), H42 *Anticipatie*, H43 *Boog en naloop*, H44 *Rigging, de basis* (armature, bones met E, Automatic Weights, Pose Mode). In het Nederlands en het Engels.
- Motor: Graph Editor als editor onder de viewport; Pose Mode-knop in de header; predicaten `keyframe_op`, `fcurve_waarde`, `animatie_verandert`, `interpolatie`, `keyframes_geselecteerd`, `handle_soort`, `botten`, `pose_gedraaid`, `gewichten`; in de beginscene `buis`, `beweging`, `ouder` en `oorsprong` (eigen draaipunt).
- Scenariotest H38–H44 (67 controles) en `leerpad/tests/regressie.ps1`: de volledige regressie vanuit een zip met één opdracht.

## [oud-0.5.0] – 3-11-2026 – Engelse versie

### Toegevoegd
- Taalkeuze Nederlands of Engels (D-63): menu met de wereldbol rechts in de leerpadbalk, en knoppen in de naamvraag bij de eerste start. De keuze wordt onthouden in de voortgang. Wisselen kan altijd, ook tijdens een demo of in Edit Mode.
- Engelse teksten voor H01–H37 (`teksten.en.yaml`), plus alle knoppen, meldingen, de voortgangskaart en de namen van de leerfasen. Objectnamen die de student ziet of typt, zijn mee vertaald in de scene en de controles (bijv. Doos/Box); textures ook als `wood.png` en `tiles.png`.
- Inspreeksite per taal: kies de taal van de zinnen; elke taal heeft eigen opnames in `audio/index.<taal>.json`, en het meeneembestand is in de taal van de zinnen. Een Engelse stem is er nog niet: de Engelse versie is voorlopig alleen tekst.
- Validator `valideer_vertaling`; headless tests voor vertaling, namen en interface (30 tests); scenariotest `gui_taal.py` met drie startpunten (46 + 8 + 9 controles).

### Gewijzigd
- De naamvraag heeft als titel alleen Axionomy en als knop OK, zodat die niet Nederlands blijven nadat je Engels kiest.

### Gerepareerd
- Foutmelding in de console als een aanwijsdoos naar een net weggegooid object wees (gevonden in de regressie, geen gevolg voor de student).

## [oud-0.4.2] – 3-11-2026 – Blok B (UV-mapping) en crash-reparatie

### Toegevoegd
- Bouwfase 3, blok B (leerfase 6, UV-mapping): H34 *Waarom UV's*, H35 *Unwrap en de UV Editor* (Smart UV Project, G en S in de UV Editor), H36 *Seams* (Alt-klik, Mark Seam, Unwrap), H37 *Textuur controleren* (Color Grid, echte textuur).
- Motor: UV Editor naast de viewport; U-menu; predicaten `uv_veranderd`, `uv_grootte`, `uv_beeld_veranderd`, `seams`, `uv_eilanden`, `uv_niet_uitgerekt`, `node_afbeelding`; hoofdstukveld `uit` (een editor tijdelijk weg voor meer ruimte); raster-textuur in de beginscene.
- Scenariotest H34–H37 (43 controles). `tools/keymap_dump.py` en `leerpad/tests/maak_voortgang.py` als hulpmiddelen.

### Gewijzigd
- Shader Editor en UV Editor zetten zichzelf passend als je een ander materiaal of object kiest.

### Gerepareerd
- Crash doordat de motor de mesh las terwijl een operator in Edit Mode liep (D-62). Zips 0.4.0 en 0.4.1 hebben dit nog: gebruik deze versie.
- Timers: alleen TIMER0 en TIMER1 blijven aan (D-58). Zip 0.4.1 zette ze allemaal aan.

## [oud-0.4.1] – 3-11-2026 – Knop Hoofdstukken en eigen stem

### Toegevoegd
- Knop *Hoofdstukken* in de leerpadbalk: alle hoofdstukken per leerfase, en springen geeft precies de interface van dat hoofdstuk, vooruit en terug (D-61). Scenariotest `gui_spring.py`.
- Inspreeksite `tools/inspreken` (D-60): alle zinnen uit de lessen, opnemen met Spatie en Enter, automatisch schoonmaken en in de juiste lesmap zetten, meeneembestand en zip voor andere sprekers. Getest met een kunstmatig signaal via de echte `MediaRecorder`; een echte microfoon nog niet.
- Headless tests voor het schoonmaken van opnames, het afspelen door de motor en de leerfasen (27 tests).

### Gewijzigd
- De stem is gekozen: Kevin spreekt zelf in (D-60). Hints spelen hun eerste zin af, net als voorheen.
- Timers: alleen TIMER0 en TIMER1 blijven aan (D-58). De eerdere regel "alle timers aan" kon Blender laten crashen.
- Menu-items staan nu altijd in dezelfde volgorde (de volgorde kon per start verschillen).

## [oud-0.4.0] – 31-10-2026 – Bouwfase 3, blok A: H29–H33

### Toegevoegd
- Bouwfase 3, blok A (leerfase 5, materialen): H29 *Wat is een materiaal* (Material-tab, New, Material Preview, Base Color), H30 *Glans en metaal* (Roughness, Metallic; goud), H31 *De Shader Editor* (nodes kiezen, verslepen, rondkijken, verbinden, Shift+A ▸ Emission; gloeiende bol), H32 *Image Texture* (Open, verbinden; houten kist en tegelvloer), H33 *Procedurele textures* (Noise Texture, Color Ramp; lava of marmer).
- Motor: Material-tab met eigen panels en mechanisme `invoer` (D-51); Shader Editor als editor onder de viewport met gefilterd Add-menu (D-57); predicaten `materiaal`, `shader_invoer`, `kleuren_verschillend`, `node_bestaat`, `node_verbonden`, `node_geselecteerd`, `node_verplaatst`, `node_beeld_veranderd`, `kleurverloop_gekleurd`; beginscene met `materiaal`; hoofdstukveld `weergave` (D-56); textures per hoofdstuk naar Afbeeldingen\Axionomy\Textures (D-54); demo-hulpen voor materialen en textures.
- `tools/textures/maak_textures.py`: zelf gemaakte textures `hout.png` en `tegels.png`.
- Headless tests voor materialen en nodes en voor timer-items (24 tests); scenariotest H29–H33 (65 controles) met echte Shift+A, node-klikken, slepen en verbinden; testhulp voor de Shader Editor in `gui_hulp.py`. Volledige regressie H01–H33: 384/384.
- Zip `dist/Axionomy-0.4.0.zip` met H01–H33. Scenariotests H24–H28 (42/42) en H29–H33 (65/65) ook vanuit de uitgepakte zip.
- `docs/05-bouwfase-3.md` met testresultaten, bevindingen en een speel-checklist.

### Gewijzigd
- Bestandskiezer: klikken, dubbelklikken en scrollen werken vanaf H27; scrollen in Outliner en Properties-editor vanaf H10 (D-53).
- Demo's spelen op een leeg toneel: de beginscene is tijdens de demo verborgen, behalve lampen, camera's en de vloer (D-55).
- Elk hoofdstuk begint in Solid, tenzij het een andere weergave vraagt (D-56).
- Meshes van de motor hebben een UV-map, zoals Blenders eigen vormen.
- PLAN: leerfasen 6–11 één nummer opgeschoven (D-48).

### Gerepareerd
- H28: afspelen met de spatiebalk bleef op één frame staan, omdat de whitelist ook Blenders timer-items uitzette (D-58). De H28-test controleert nu of de frames echt doorlopen.
- H27: de hint vroeg om dubbelklikken in de bestandskiezer, maar dat stond dicht; ook Esc en Enter werkten daar niet (D-53).
- Herhaal tijdens een demo liet de demo-objecten van de vorige keer staan.
- Crash bij een klik in de Outliner vlak nadat de motor de scene opnieuw had opgebouwd (D-59).
- Waarschuwing over een ongeldige escape (`\B`) in een docstring van `predicaten.py`.

## [oud-0.3.0] – 30-10-2026 – Bouwfase 2: H14–H28

### Toegevoegd
- Bouwfase 2, blok D (leerfase 3, Edit Mode): H14 *Waar bestaat een model uit?* (Tab, vertices/edges/faces), H15 *Selecteren in Edit Mode* (Select Mode 1/2/3, X-Ray), H16 *Vervormen* (G/R/S op onderdelen; piramide), H17 *Extruderen* (E; toren met uitbouw), H18 *Loop cuts* (Ctrl+R, scrollwiel; raster).
- Motor: header-elementen Object/Edit Mode, Select Mode en X-Ray (D-44); predicaten `modus_is`, `selectiemodus`, `mesh_selectie`, `mesh_aantal`, `mesh_gegroeid`, `mesh_vervormd`, `hoogste_vertex`, `punt_boven`, `mesh_breedte` (D-45); `space.` als begin van een eigenschap-pad; terug naar Object Mode vóór de scene wordt vervangen.
- Scenariotest H14–H18 (39 controles; loop cuts met de echte muis en het scrollwiel).
- Bouwfase 2, blok E (leerfase 3 af): H19 *Insetten* (I; bak), H20 *Bevelen* (Ctrl+B, segmenten, A; dobbelsteen), H21 *Normalen* (Face Orientation, Shift+N), H22 *Modifiers* (Modifier-tab, Subdivision Surface, Levels, Shade Smooth; kussen), H23 *Spiegelen* (Mirror; **fase-project mok**).
- Motor: `alleen_in` voor hoofdstukgebonden UI (D-46); gefilterde menu's Add Modifier en rechtsklik in Object Mode, met eigenschappen per item (D-47); predicaten `normalen_buiten`, `modifier`, `modifier_eigenschap`, `glad`, `properties_tab`, `hol`; beginscene met `omgedraaid`; demo-hulp `schuif`.
- Scenariotest H19–H23 (35 controles; Add Modifier en rechtsklik via de echte menu's).
- Bouwfase 2, blok F (leerfase 4, Bouwfase 2 af): H24 *Viewport Shading*, H25 *De camera* (camera-view, Focal Length, kadreren), H26 *Licht* (Power, Sun, kleur), H27 *Eerste render* (F12, Image ▸ Save As), H28 *Eerste animatie* (Timeline, keyframes met I, spatie, Ctrl+F12 naar MP4). *Eerste animatie* is H28 in plaats van H27b (D-48).
- Motor: header-element Viewport Shading; mechanisme `voorkeur` (camera- en perspectiefknoppen bij de gizmo); Timeline als editor onderin; beginscene-soorten camera en licht; render-instellingen per hoofdstuk met uitvoer naar Afbeeldingen\Axionomy (D-49); handlers voor render en animatie-render; predicaten `in_camerabeeld`, `gerenderd`, `animatie_gerenderd`, `keyframes`, `bestand_bewaard`, `speelt`; het render-venster (tijdelijk scherm) wordt overgeslagen (D-50).
- Zip `dist/Axionomy-0.3.0.zip` met H01–H28. Volledige regressie vanuit de uitgepakte zip: alle zeven scenariotests groen, 318/318 controles.

## [oud-0.2.0] – 30-10-2026 – Bouwfase 2: H03–H13

### Toegevoegd
- Bouwfase 2, blok A: H03 *Standpunten* (Navigation gizmo, Orthographic/Perspective), H04 *Draaien* (R, R + as, graden typen; pijl naar een doel), H05 *Schalen* (S, S + as, factor typen; van kubus naar plank).
- Motor: navigatie-gizmo als ontgrendelbare gizmo; predicaten `perspectief`, `gedraaid`, `geschaald`, `schaal_bij`, `wijst_naar`; stapoptie `nieuwe_scene` (D-35); een doelvak kan een object volgen; demo-hulpen `aanzicht`, `rek`, `kantel`, `pijl`.
- Scenariotest H03–H05 (36 controles, met echte klikken op de Navigation gizmo); headless tests 22.
- Bouwfase 2, blok B: H06 *De Toolbar* (Move, Rotate, Scale), H07 *Het draaipunt* (Origin, 3D Cursor, Pivot Point; deur laten scharnieren), H08 *Wereld en lokaal* (Transform Orientation), H09 *Meer vormen* (Add-menu, Shift+D, X; toren bouwen), H10 *De Outliner* (selecteren, hernoemen, verbergen).
- Motor: mechanismen `regio`, `gereedschap` (Toolbar met filter), `header` (Pivot Point, Transform Orientation), `menu` (gefilterd Add-menu) en `editor` (Outliner rechts); predicaten `gereedschap_actief`, `eigenschap` (veilig pad lezen), `cursor_bij`, `punt_van_object_bij`, `verplaatst_lokaal`, `aantal`, `meer_objecten`, `minder_objecten`, `hoogste_punt`, `verborgen`; beginscene-soorten plank, bol en cilinder; demo-hulpen `plank` en `draai_om`.
- Scenariotest H06–H10 (43 controles), ook vanaf elk hoofdstuk te starten.
- Bouwfase 2, blok C: H11 *Exacte getallen* (Properties-editor: Location, Rotation, Scale), H12 *Ouders en kinderen* (Shift-klik, Ctrl+P, Alt+P; zonnestelsel), H13 *Groeperen* (Collections met M; fase-project sneeuwpop).
- Motor: Properties-editor onder de Outliner met tab- en panelfilter (D-41); mechanisme `panel`; predicaten `object_eigenschap`, `actief`, `ouder_is`, `collectie`, `collectie_verborgen`; beginscene met `schaal`; `nieuwe_scene: leeg` (D-43).
- Scenariotest H11–H13 (34 controles); gedeelde testhulp (Outliner-regels, typen, menu zoeken) in `gui_hulp.py`.
- Zip `dist/Axionomy-0.2.0.zip` met H01–H13; scenariotest H11–H13 vanuit de uitgepakte zip 34/34.
- Scenariotests melden apart als het testvenster bedekt was (dan werken schermafdrukken en gizmo-aanwijzen niet).

### Gewijzigd
- Doelvakken worden altijd bovenop getekend (ook als ze in een object liggen).
- `punt_dichtbij`/`punten_bekeken` meten met kijkrichting en afstand in plaats van de schermprojectie (D-36).

## [oud-0.1.0] – 30-10-2026 – Bouwfase 1

### Toegevoegd
- Lesmotor `leerpad/`: lessen inlezen en valideren (eigen validator met de didactische regels), UI-register met de mechanismen toets, overlay, gizmo en leerpadknop, sneltoets-whitelist, onthulling, predicaten (kijken, objecten, gebeurtenissen, combinaties), stappenmotor met de regels uit D-29, vangnet (hint, herhaal, reset stap via momentopname, vorig hoofdstuk, beginbeeld, vrij spelen), voortgang (JSON, atomisch, back-up), voortgangskaart (PNG), demospeler, audio-afspelen per zin.
- Leerpadbalk, ondertitelkaart en aanwijzen in 3D; naamvraag bij de eerste start.
- `Start.bat` en app-template `Axionomy` (zonder startup.blend, D-30).
- H01 *De ruimte* (12 stappen) en H02 *De kubus* (10 stappen), elk met demo, hints, eindopdracht en terugblik met herhaling en verdieping.
- PyYAML 6.0.3 (MIT) meegeleverd in `leerpad/vendor/yaml`, zonder C-versnelling.
- `tools/valideer_lessen.py`; headless tests (20) en een scenariotest voor H01 en H02 (84 controles) met `leerpad/tests/draai_gui.ps1`.
- `docs/03-bouwfase-1.md` met testresultaten, bevindingen en een speel-checklist.
- DECISIONS D-28 (doorbouwen zonder tussenpoorten) t/m D-33.
- Stem-pipeline `tools/stem/maak_audio.py` (Piper, Chatterbox, Parkiet; lexicon `tools/stem/lexicon.yaml`; cache op hash; duurcontrole per fragment). Zonder standaardstem: de keuze is aan Kevin. Getest in een proefmap; `lessen/` heeft nog geen audio.

### Gewijzigd
- De zip bevat nu Axionomy zelf (`dist/Axionomy-0.1.0.zip`) in plaats van de PoC; `tools/zip/Start-Axionomy.bat` vervalt, `Start.bat` staat bovenin.

## [oud-0.0] – 30-10-2026 – Bouwfase 0

### Gewijzigd
- Naam: **Axionomy** (app-template, gebruikersmap, zip); het Python-pakket blijft `leerpad` (D-24).
- Muis met scrollwiel verplicht; invoerkeuze muis/touchpad vervalt (D-23). Knop-contextmenu geaccepteerd (D-26).

### Toegevoegd
- Portable zip van de PoC: `tools/zip/maak_zip.py` maakt `dist/Axionomy-PoC-0.3.zip` (413 MB, Blender 5.2.3 + PoC, zonder tests en caches) met `Start-Axionomy.bat` en `LEESMIJ.txt`. Het startbestand waarschuwt als de zip niet is uitgepakt of te diep staat (Blender leest geen paden boven 260 tekens). `draai_poc_test.ps1 -Pakket <map>` test een uitgepakte zip: 56/56. `tools\zip\Maak-Zip.bat` maakt de zip met de Python van Blender zelf, zonder eigen Python-installatie.
- Bouwfase 0, stap 0.4: lokale stemtest. Piper (5 CC0-stemmen), Chatterbox Multilingual (2 varianten) en Parkiet; luisterpagina `docs/stemtest/index.html` met blind luisteren en beoordelingsformulier; verslag `docs/02-stemtest.md`. XTTS-v2 bewust overgeslagen (licentie vraagt expliciet akkoord).
- README.md en .gitattributes; remote `mediavormgever-3D/Axionomy` op GitHub.
- Bouwfase 0, stap 0.3: proof of concept in `poc/` (`Start-PoC.bat`, app-template `LeerpadPoC`) en `docs/01-poc-onthulling.md`. Lege viewport, één stap ontgrendelen en weer vergrendelen; automatische GUI-test met gesimuleerde invoer (56/56), pixelvergelijking met een positieve controle, checklist voor Kevin.
- `DECISIONS.md`: D-26 (knop-contextmenu als restrisico), D-27 (F3 dicht); aanvullingen op D-04 (`TEMP`/`TMP` omleiden) en D-06 (bron-keymaps aanpassen).
- Blender 5.2.3 staat nu in `app/blender/` (niet in git).
- Bouwfase 0: `docs/00-bronanalyse.md`. De bron is Blender 5.2.0 LTS (volledige release-bronboom, geen build, geen bibliotheken) en de Python-mogelijkheden voor interface-onthulling zijn in kaart gebracht.
- Bouwfase 0: `PLAN.md` (architectuur, bouwfasen, curriculumvoorstel, risico's, open vragen) en `DECISIONS.md` (D-01 t/m D-18).
- Bronanalyse §3b: headless API-controle op de portable Blender 5.2.3 LTS die in de projectmap verscheen.
- `.gitignore`: `source files/`, `app/`, de Blender-binary en gegenereerde bestanden blijven buiten git.
