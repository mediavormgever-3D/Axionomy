# DECISIONS

Elke ontwerpkeuze met reden. Status:
- **Genomen**: klein en omkeerbaar, binnen mijn opdracht.
- **Voorstel**: wacht op Kevin.
- **Kevin**: door Kevin besloten.

Zekerheidslabels: [Zeker] / [Waarschijnlijk] / [Giswerk].

---

### D-01 Projectroot is deze map; `source files/` blijft buiten git
**Status:** Genomen (30-10-2026)
**Keuze:** De repository is `Axionomy/`, met de structuur uit de opdracht direct daaronder. De opdracht noemt de root `blender-leerpakket/`; die naam gebruiken we voor de zip die `bouw_pakket.py` maakt, tot er een definitieve naam is (vraag 10). `source files/` (1,9 GB) en `app/` (de Blender-binary) komen niet in git.
**Reden:** Je Blender-bron staat hier al. Een extra submap maakt alle paden een niveau dieper zonder voordeel. Binaries en de bronboom horen niet in een git-repo.
**Alternatief:** een submap `blender-leerpakket/`. Dat is later eenvoudig te verplaatsen.

### D-02 Officiële portable Blender 5.2.3 LTS, ongewijzigd; geen eigen build
**Status:** Kevin (30-10-2026: "Gebruik die, 5.2.3")
**Keuze:** De officiële Windows x64-build van Blender **5.2.3 LTS**, ongewijzigd, in `app/blender/`. Die staat nu nog als `blender-5.2.3-windows-x64/` in de projectroot.
**Reden:** Dezelfde LTS-reeks als de bron die jij klaarzette (5.2.0), maar met de nieuwste bugfixes. De API-controles zijn op 5.2.3 zelf gedaan [Zeker, bronanalyse §3b]. Alles wat we nodig hebben, lijkt met Python te kunnen (bronanalyse §5) [Waarschijnlijk]. Op deze pc ontbreken compiler en bibliotheken [Zeker]. Een eigen build kost uren per build en onderhoud bij elke update, en bij een gewijzigde binary moet je ook de gewijzigde bron aanbieden (GPL).
**Gevolg:** de bronvermelding in het pakket verwijst naar de broncode van 5.2.3, niet naar de 5.2.0-map.
**Wanneer heroverwegen:** als de PoC een gat laat zien dat aantoonbaar niet met Python te dichten is. Dan stop ik en leg ik het aan je voor.

### D-03 Een app-template als drager, met een dunne schil naar `leerpad/`
**Status:** Genomen (PoC en Bouwfase 1; zie D-30: zonder startup.blend/userpref.blend)
**Keuze:** Blender start met `--app-template <Pakketnaam>`. De template (`app_template/<Pakketnaam>/`) bevat `startup.blend` (lege scene en layouts), `userpref.blend` (keymap- en app-voorkeuren) en een `__init__.py` die het pakket `leerpad/` laadt.
**Reden:** Dit is het officiële Blender-mechanisme om een "eigen Blender" te maken: eigen startscene, eigen voorkeuren en speciale app-vlaggen (hoeken splitsen en randen verslepen uit) [Zeker, bronanalyse §4]. Een losse add-on kan geen eigen startup-bestand meenemen; met alleen `--python` mis je de voorkeuren.
**Afwijking van de richtlijn:** de extra map `app_template/`. Blender zoekt templates op een vaste plek (`<scripts>/startup/bl_app_templates_system/`); via `BLENDER_SYSTEM_SCRIPTS` wijzen we die plek aan in de pakketmap [Zeker].

### D-04 Isolatie via een eigen gebruikersmap op de laptop van de student
**Status:** Genomen (na antwoord Kevin: eigen laptops)
**Keuze:** `Start.bat` maakt `%APPDATA%\Axionomy\blender` aan en zet `BLENDER_USER_RESOURCES` daarop. De voortgang komt in `%APPDATA%\Axionomy\`. Het pakket schrijft niets in zijn eigen map. Voorkeuren worden nooit automatisch opgeslagen (`use_preferences_save = False`).
**Reden:** De eigen Blender (portable of geïnstalleerd) van de student blijft onaangeroerd, en andersom. De voortgang overleeft het vervangen van de pakketmap door een nieuwe versie; studenten gooien de oude map vaak gewoon weg [Giswerk]. De map moet vooraf bestaan, anders negeert Blender de variabele en valt hij terug op zijn normale map [Waarschijnlijk, `appdir.cc:506`]. Daarom maakt `Start.bat` hem eerst aan.
**Alternatief:** alles in de pakketmap (echt "portable", bijv. op een USB-stick). Dan raakt de student zijn voortgang kwijt bij een update.
**Aanvulling na PoC (B6):** `Start.bat` zet ook `TEMP` en `TMP` naar `%APPDATA%\Axionomy\tmp`. Anders schrijft Blender `quit.blend`, autosaves en crashlogs naar de algemene Windows-tempmap, en overschrijft het daar de `quit.blend` van de gewone Blender van de student [Zeker, gemeten].

### D-05 De bovenbalk wordt de leerpadbalk
**Status:** Kevin (30-10-2026: "Yes, prima")
**Keuze:** We vervangen de inhoud van Blenders Topbar (`TOPBAR_HT_upper_bar.draw`) door onze eigen balk. Blenders menu's (File, Edit, ...) verschijnen daarin pas als een hoofdstuk ze ontgrendelt.
**Reden:** De Topbar is in een normaal hoofdvenster niet te verwijderen zonder C++ [Zeker, bronanalyse §5.2]. Echte Blender-knoppen klikken betrouwbaarder dan zelfgetekende knoppen met muisdetectie. Het leerpad krijgt zo een vaste, voorspelbare plek.
**Alternatief:** de modus *Toggle Fullscreen Area*. Die werkt alleen zolang er één editor is, dus maar tot ongeveer H09.

### D-06 Sneltoetsen: whitelist (alles dicht tenzij ontgrendeld)
**Status:** Genomen
**Keuze:** Bij elke wijziging in de ontgrendeling zet de motor `active` van elk niet-modaal keymap-item op uit, tenzij het op de whitelist staat. Modale keymaps (bijv. bevestigen/annuleren/asbeperking tíjdens G) blijven aan, omdat ze alleen werken binnen een operator die al toegestaan is.
**Reden:** Een blacklist mist altijd iets. Met een whitelist kan een automatische test bewijzen dat er niets openstaat wat niet open hoort. F3 en spatie (`wm.search_menu`) zitten standaard dicht.
**Aanvulling na PoC (B3):** de whitelist past de **bron**-keymaps aan (`keyconfigs.active` + `keyconfigs.addon`) en roept daarna `keyconfigs.update()` aan. Wijzigingen in alleen de gebruikers-keymap gingen bij een herbouw soms verloren [Zeker, gemeten]. De audit kijkt naar de gebruikers-keymap, want die gebruikt Blender echt.

### D-07 Detectie op toestand, niet op knoppen
**Status:** Genomen
**Keuze:** Een stap is klaar als een predicaat over de toestand waar is (de kubus staat ≥ 1 m verderop). De motor controleert met `bpy.app.timers` (5×/s) en `depsgraph_update_post`. `WindowManager.operators` is een extra signaal waar nodig.
**Reden:** Er bestaat geen algemene Python-hook "operator uitgevoerd" [Zeker], en `msgbus` meldt verplaatsen in de viewport niet [Zeker]. Toestand controleren werkt ongeacht de route (sneltoets, pijl, gereedschap) en overleeft Undo.

### D-08 UI-register met stabiele ID's
**Status:** Genomen
**Keuze:** Lessen verwijzen alleen naar ID's (`gizmo.verplaats`). `lessen/_ui_register.yaml` koppelt elke ID aan een van ongeveer tien mechanismen in de motor.
**Reden:** Zo kan een nieuw hoofdstuk zonder code. En als Blender bij een update iets hernoemt, hoeft het maar op één plek te worden aangepast.

### D-09 Lessen in YAML; PyYAML pure-Python meeleveren; eigen schemavalidator
**Status:** Genomen
**Keuze:** Auteurs schrijven YAML. Het pakket levert PyYAML in pure-Python-modus mee (MIT-licentie). De validator is eigen, kleine code, zonder `jsonschema`. `valideer_lessen.py` draait met de Python van Blender zelf.
**Reden:** YAML is prettiger te schrijven voor docenten dan JSON. Blender levert geen PyYAML mee [Zeker]. `jsonschema` heeft gecompileerde afhankelijkheden. Een docent die een hoofdstuk toevoegt, hoeft zo niets te installeren.

### D-10 Eén zin = één ondertitel = één audiobestand
**Status:** Genomen
**Keuze:** Ondertitel en stem synchroniseren per zin. De cache-sleutel is een hash van (engine + stem + lexiconversie + zin).
**Reden:** Dat is eenvoudig en robuust. Een gewijzigde zin raakt alleen zijn eigen bestand, en er is geen woordtiming van de TTS-dienst nodig.

### D-11 *Reset stap* via een momentopname bij het begin van de stap
**Status:** Genomen (Bouwfase 1: werkt, getest in de scenariotest H02)
**Keuze:** Bij elke stapstart slaat de motor een kopie van de scene op in de tijdelijke map van de student. Reset laadt die terug zonder de UI te laden en past daarna de onthulling opnieuw toe.
**Reden:** Dit werkt voor elke toestand, ook voor een bewerkte mesh in latere hoofdstukken, zonder dat elke les zijn scene zelf hoeft te beschrijven.
**Risico:** laden kost tijd en kan handlers verstoren [Waarschijnlijk oplosbaar met `@persistent`]. Het alternatief is een declaratieve beginscene per stap.
**Na Bouwfase 1:** werkt [Zeker, getest]. Alles wat het laden moet overleven, is `persistent` (handlers en de tik-timer); niet-persistente timers verdwijnen bij het laden. Het laden gebeurt in de knop-operator zelf, niet in een timer.

### D-12 Voortgang: JSON met schemaversie, atomisch, met back-up
**Status:** Genomen
**Reden:** JSON is leesbaar voor jou en zit in de standaard-Python. Atomisch schrijven voorkomt een kapot bestand als de pc uitvalt. Met de schemaversie kunnen we later migreren.

### D-13 Licenties
**Status:** Voorstel
**Keuze:** De lesmotor (`leerpad/`, `tools/`, `app_template/`) wordt GPL-3.0-or-later. Voor lesteksten, audio en afbeeldingen kiest de school zelf (bijv. CC BY-SA 4.0). We leveren Blenders `license/` en `copyright.txt` mee, plus een `BRONNEN.md` met de bronvermelding. Het pakket krijgt een eigen naam en pictogram, niet het Blender-logo.
**Reden:** Code die `bpy` gebruikt, hoort GPL-compatibel te zijn [Waarschijnlijk]. Inhoud is geen code.

### D-14 Platformcode gescheiden, `pathlib` overal
**Status:** Genomen
**Keuze:** Alles wat Windows-specifiek is (`%APPDATA%`, gebruikersnaam, Verkenner openen), staat in `leerpad/platform/windows/`. De motor vraagt paden op via één functie.

### D-15 Twee namen voor "fase"
**Status:** Genomen
**Keuze:** *Bouwfase 0–4* voor de ontwikkeling, *Leerfase 1–11* voor het curriculum.
**Reden:** Je opdracht gebruikt "fase" voor beide; zo raken ze niet door elkaar.

### D-16 Didactische regels in het schema
**Status:** Genomen
**Keuze:** De validator dwingt af: hoogstens één `nieuw`-element per stap, tekst in de volgorde `waarom` → `hoe`, en per hoofdstuk een leerdoel, eindopdracht en terugblik.
**Reden:** Jouw principes uit §5 worden zo automatisch bewaakt, ook als later iemand anders hoofdstukken schrijft.

### D-17 Demo's in Python per hoofdstuk, met hulpfuncties, en ze ruimen zichzelf op
**Status:** Genomen
**Keuze:** `lessen/hXX/demo.py` gebruikt hulpfuncties uit `leerpad/engine/demo.py`. Alles wat een demo maakt, wordt na afloop verwijderd; de scene staat daarna weer op de beginstand van het hoofdstuk.
**Reden:** Je opdracht vraagt om `demo.py`. Met de hulpfuncties blijven demo's kort en consistent, en de student ziet nooit restanten van een demo.

### D-19 Voortgang inleveren als afbeelding: de voortgangskaart (PNG)
**Status:** Genomen (op basis van antwoord Kevin: inleveren via Canvas, meestal plaatje of video)
**Keuze:** Het pakket maakt per hoofdstuk, en op verzoek, één PNG met naam, hoofdstuk, datum, een beeld van de eindopdracht, een hoofdstukkenstrook, tijd en hints. Het bestand komt in `Afbeeldingen\Axionomy\`, en die map wordt geopend. De interne JSON blijft de bron van waarheid.
**Reden:** Canvas-inleveropdrachten met afbeeldingen zijn de gewoonte; een docent ziet zo in één oogopslag wat er gedaan is, zonder extra tool. Het beeld van de eindopdracht laat zien dat de student het echt heeft gemaakt.
**Bewust niet:** een controlecode tegen knoeien. Die zou alleen schijnveiligheid geven, omdat de sleutel in het pakket zou zitten. Wil je dat toch, dan kan het later.

### D-20 *Eerste animatie* direct na *Eerste render* (H27b)
**Status:** Genomen (Kevin liet de keuze aan mij)
**Keuze:** Een kort hoofdstuk met de Timeline, twee keyframes en afspelen, en de animatie inleveren als video. De verdieping (Graph Editor, de 12 principes, rigging) blijft in leerfase 7.
**Reden:** Bouwfase 2 eindigt zo bij een echte mijlpaal (eerste render én eerste beweging), en het past de spiraalopbouw: eerst proeven, later verdiepen. Beweging motiveert sterk, en keyframes vragen niets uit de materialen- of UV-hoofdstukken.

### D-21 H02: eerst de verplaatspijlen, daarna G
**Status:** Genomen (Kevin liet de keuze aan mij)
**Keuze:** Na het selecteren verschijnen de gekleurde pijlen (object-gizmo). De student sleept eerst de rode pijl en leert daarna G als "de snelle manier", met X/Y/Z voor asbeperking.
**Reden:** De pijlen zijn zichtbaar en klikbaar, en hebben dezelfde kleuren als de assen uit H01: directe spiraal, concept vóór gereedschap. Ze vragen geen Toolbar (`show_gizmo_object_translate` werkt los van het actieve gereedschap [Zeker dat de eigenschap bestaat]). G komt meteen daarna, omdat internettutorials die overal gebruiken.

### D-22 Uitlegstappen met *Verder*; terugblik met herhaling en verdieping
**Status:** Genomen (Kevin: "Ja prima. Eventueel met suggesties voor verdieping of herhaling? Externe bronnen?")
**Keuze:** Een stap zonder Blender-handeling (welkom, concept, terugblik) mag eindigen met de knop *Verder*. De validator staat dit alleen toe als de stap **geen** `nieuw`-element heeft: wie iets nieuws leert, moet het ook doen. De terugblik heeft optioneel `herhaling` (interne sprongen) en `verdieping` (externe links, openen in de browser).
**Reden:** Concept-stappen ("de Z-as is omhoog") hebben niet altijd een zinnige handeling. De regel voorkomt dat *Verder* een sluiproute wordt om oefenen over te slaan. Externe links maken het pakket niet afhankelijk van internet: zonder verbinding werkt alles, behalve die links.

### D-23 Muis met scrollwiel verplicht
**Status:** Kevin (30-10-2026: "Ja")
**Keuze:** Een muis met klikbaar scrollwiel is verplicht. Dat staat in de studenthandleiding en wordt bij de eerste start één keer gemeld. Lesteksten gaan uit van een muis. Er is geen invoerkeuze en er zijn geen aparte touchpad-teksten.
**Reden:** Blender is ontworpen voor een driekopsmuis, en H01 leunt op de middelste muisknop. Eén invoermethode houdt de lessen eenvoudig. Een touchpad werkt waar Blender dat vanzelf ondersteunt, want de predicaten kijken naar de toestand (D-07), maar dat beloven we niet.
**Vervangt:** het eerdere voorstel met een invoerkeuze tussen muis en touchpad.

### D-24 Naam Axionomy; Python-pakket `leerpad`
**Status:** Kevin (30-10-2026: naam "Axionomy")
**Keuze:** Zichtbare naam, app-template, gebruikersmap (`%APPDATA%\Axionomy`), map voor voortgangskaarten (`Afbeeldingen\Axionomy`) en de naam van de zip: **Axionomy**. Het Python-pakket van de lesmotor heet `leerpad`, zoals in de architectuur van de opdracht. De naam staat op één plek in de code.
**Opmerking [Giswerk]:** de naam doet denken aan "Blender" en "Cinema 4D" (een merk van Maxon). Voor gebruik binnen de opleiding zie ik geen probleem. Gaat het pakket ooit publiek, dan is het verstandig om dit kort te laten checken.

### D-25 Proof of concept in `poc/`, als wegwerpcode
**Status:** Genomen
**Keuze:** De PoC heeft een eigen map, een eigen startscript (`poc/Start-PoC.bat`) en een eigen app-template (`LeerpadPoC`). De echte motor wordt in Bouwfase 1 opnieuw en netjes opgebouwd volgens §2.
**Reden:** Bouwfase 1 begint pas na jouw poort. Zo blijft de PoC een meetinstrument: de uitkomsten nemen we mee, de code niet automatisch.

### D-26 Knop-contextmenu (rechtsklik op een knop) accepteren als restrisico
**Status:** Kevin (30-10-2026: "Yes")
**Keuze:** We laten het menu staan dat Blender toont bij een rechtsklik op een knop (*Add to Quick Favorites*, *Online Manual*, *Header ▸ Show Menus*).
**Reden:** Het wordt in C getekend, buiten de keymaps, en is met Python niet uit te zetten [Waarschijnlijk]. Geen van de drie items geeft toegang tot verborgen functies: Q staat dicht, voorkeuren worden niet opgeslagen, *Show Menus* doet niets bij de leerpadbalk, en *Online Manual* opent alleen een webpagina. Het alternatief, een eigen build, staat niet in verhouding.

### D-27 F3 blijft dicht tot de menu's zelf gefilterd zijn
**Status:** Genomen
**Keuze:** `wm.search_menu` (F3, spatie) wordt pas ontgrendeld als de motor de menu-`draw()`'s zo heeft vervangen dat F3 alleen ontgrendelde items vindt, of in de allerlaatste leerfase.
**Reden:** F3 doorzoekt álle menu's van een editor, ook als de header verborgen is [Zeker, PoC B5]. Een vroeg geopende F3 zou in één klap de hele Blender ontsluiten.

### D-18 H01 en H02 met een tussenpoort
**Status:** Vervangen door D-28
**Keuze:** In Bouwfase 1 bouw ik eerst H01. Jij speelt het, en pas daarna bouw ik H02.
**Reden:** Zo volgt het werk zowel jouw regel "geen hoofdstuk N+1 vóór N is goedgekeurd" als jouw definition of done voor fase 1 (H01 en H02 samen).

### D-28 Doorbouwen zonder tussenpoorten
**Status:** Kevin (30-10-2026: "Ok, Bouw gewoon alle fases, dit werkt!")
**Keuze:** Na de PoC geeft Kevin akkoord op Bouwfase 0 en op doorbouwen. Ik bouw de bouwfasen en hoofdstukken achter elkaar, zonder te wachten op een poort per hoofdstuk (vervangt D-18). Elk hoofdstuk krijgt wel automatische tests, een checklist en een eigen commit, zodat Kevin achteraf per hoofdstuk kan spelen en bijsturen.
**Blijft staan:** de keuze van de stem-engine is aan Kevin. Tot die keuze er is, werken de lessen met ondertitels zonder stem; de stem-pipeline en het afspelen worden wel gebouwd, zodat de audio er later zonder codewijziging bij kan.
**Risico:** fouten in de didactiek van een vroeg hoofdstuk werken door in latere. Dat vang ik op door teksten in YAML te houden, zodat bijsturen geen codewerk is.

### D-29 Wanneer een stap klaar is
**Status:** Genomen (Bouwfase 1)
**Keuze:** Een stap is klaar als het predicaat waar is, er **geen modale operator** loopt, de stap minstens **1,5 s** loopt, en het predicaat niet al waar was bij het begin van de stap (dan moet het eerst onwaar worden). Na "Goed zo!" (1,2 s) volgt de volgende stap.
**Reden:** Zonder de modale regel gaat een stap open midden in een sleepbeweging; met de regel telt de toestand bij het loslaten. De minimale tijd geeft de student tijd om de eerste zin te lezen. De "al waar"-regel voorkomt dat een stap vanzelf slaagt omdat het beeld toevallig al goed stond. Die beginstand wordt gemeten op het moment dat de stap begint, niet een tik later: een snelle klik op *Beginbeeld* telde anders als "al waar" [Zeker, gemeten].

### D-30 Geen startup.blend en userpref.blend; de motor bouwt alles bij het starten
**Status:** Genomen (Bouwfase 1; vult D-03 aan)
**Keuze:** De app-template heeft alleen `__init__.py`. Indeling, scene, voorkeuren en sneltoetsen zet de motor bij elke start zelf, zoals in de PoC. `tools/bouw_startup.py` vervalt.
**Reden:** Eén bron van waarheid (de code), niets binairs in git, en de PoC bewees dat het betrouwbaar werkt. De fabrieksscene wordt bij het starten leeggemaakt.

### D-31 Objectnamen zoals Blender ze maakt (Cube), uitleg in het Nederlands
**Status:** Genomen
**Keuze:** De kubus in H02 heet `Cube`, zoals na *Add ▸ Mesh ▸ Cube*. In de uitleg heet hij "de kubus".
**Reden:** De interface is Engels (opdracht). Zodra de Outliner verschijnt, ziet de student dezelfde namen als in elke tutorial.

### D-32 H01: Y-as met een kwartslag, niet "langs de Y-as kijken"
**Status:** Genomen
**Keuze:** Bij de X-as draait de student tot de rode lijn horizontaal loopt (vooraanzicht); bij de Y-as draait hij een kwartslag tot de groene lijn horizontaal loopt (zijaanzicht).
**Reden:** Wie de X-as horizontaal heeft, kijkt al langs de Y-as; die stap zou dan vanzelf goed zijn. Een kwartslag laat bovendien zien dat de assen vast liggen en alleen het beeld draait.

### D-33 Pannen: afstand relatief aan het zoomniveau
**Status:** Genomen
**Keuze:** `kijkpunt_verschoven` kan relatief werken (`relatief: true`): de stap Schuiven vraagt 10% van de kijkafstand.
**Reden:** Een vaste meter is na het inzoomen een enorme sleepbeweging en vooraf een heel kleine [Zeker, gemeten in de scenariotest].

### D-34 H03: aanzichten via de navigatie-gizmo, niet via het numpad
**Status:** Genomen (Bouwfase 2)
**Keuze:** H03 leert voor-, zij- en bovenaanzicht met de klikbare *Navigation gizmo* rechtsboven. Het numpad komt niet in de lessen; de extra knoppen naast de gizmo (zoom, pan, camera) blijven uit.
**Reden:** Veel laptops hebben geen numpad. De gizmo heeft de kleuren van de assen uit H01, dus het sluit aan. Met *Auto Perspective* (aan) wordt een aanzicht vanzelf *Orthographic*; zo komt het verschil tussen perspectief en orthografisch er vanzelf bij.

### D-35 Eindopdrachten mogen met een verse scene beginnen
**Status:** Genomen
**Keuze:** Een stap met `nieuwe_scene: true` bouwt de beginscene van het hoofdstuk opnieuw (bijv. een kubus met schaal 1). Na *Reset stap* niet: dan geldt de momentopname.
**Reden:** Na drie oefenstappen staat een object vaak scheef of geschaald. Een eindopdracht als "maak een plank van 4 × 1 × 0,2 m" is anders rekenwerk in plaats van oefenen.

### D-36 "Dichtbij en midden in beeld" gemeten aan kijkrichting, niet aan het scherm
**Status:** Genomen
**Keuze:** `punt_dichtbij` en `punten_bekeken` rekenen met de kijkrichting en de afstand (binnen ± 10° bij `midden: 0.5`), niet met de projectie op het scherm.
**Reden:** Blender werkt de projectiematrix pas bij met de volgende tekenbeurt. Wordt het venster even niet getekend (bedekt), dan telden stippen niet [Zeker, gemeten]. De nieuwe meting is ook onafhankelijk van venstergrootte en beeldverhouding.

### D-37 Header van de viewport: alleen draw() vervangen, de klasse blijft
**Status:** Genomen (Bouwfase 2, blok B)
**Keuze:** Voor de header van de 3D-viewport vervangt de motor alleen `VIEW3D_HT_header.draw`; de klasse blijft geregistreerd. Ook de Toolbar (`tools_from_context`) en het Add-menu (`VIEW3D_MT_add.draw`) krijgen een filter in plaats van een vervanging.
**Reden:** Add-ons hangen bij het starten iets aan de header (Cycles: `VIEW3D_HT_header.append`). Met de klasse weg mislukte het registreren van Cycles [Zeker, gemeten]; dan zou renderen in H27 niet werken. Bij de Topbar speelt dit niet.

### D-38 Outliner: alleen kijken, klikken, hernoemen en het oogje
**Status:** Genomen
**Keuze:** De Outliner verschijnt rechts (22%), zonder header. Open: aanwijzen, klikken (selecteren), uitklappen, dubbelklik (hernoemen) en de knoppen in de regel (oogje). Dicht: slepen (ouder maken, verplaatsen naar een collection), rechtsklik, Delete/X, A, H, C en de weergavemodus.
**Reden:** Slepen in de Outliner maakt ouder-kindrelaties; dat komt pas in H12. De weergavemodus *Data API* zou alles openzetten. Het oogje is een knop en dus niet via de whitelist dicht te zetten; dat is ook de bedoeling, want het hoort bij H10.

### D-39 De 3D Cursor zet je op een object, niet op een leeg stuk grid
**Status:** Genomen (didactiek H07, H09)
**Keuze:** De teksten laten de student de 3D Cursor met Shift + rechtsklik op een object zetten.
**Reden:** Op een leeg stuk grid zet Blender de cursor op dezelfde kijkdiepte als ervoor, niet op de vloer. In de test kwam een kegel zo 2,7 m onder het grid terecht [Zeker, gemeten]. Op een object landt de cursor precies op het oppervlak.

### D-40 Wat elk hoofdstuk terugzet
**Status:** Genomen
**Keuze:** Bij het begin van een hoofdstuk zet de motor terug: alle objecten en collections weg, 3D Cursor naar de oorsprong, Pivot Point *Median Point*, oriëntatie *Global*, en het gereedschap *Select Box*. Een verse scene binnen een hoofdstuk (`nieuwe_scene`) zet alleen de objecten terug.
**Reden:** Met bijv. Scale actief tekent Blender de Move gizmo niet, en een Pivot Point op *3D Cursor* uit H07 zou H08 verwarrend maken. Binnen een hoofdstuk moet een instelling die de student net koos (Pivot Point in de eindopdracht van H07) juist blijven staan.

### D-41 Properties-editor onder de Outliner, met alleen ontgrendelde tabs en panels
**Status:** Genomen (Bouwfase 2, blok C)
**Keuze:** De Properties-editor komt onder de Outliner (40%), zonder header. Tabs gaan aan via `show_properties_*`; binnen een tab tonen alleen ontgrendelde panels. H11 opent alleen de Object-tab met de naam en *Transform*.
**Hoe:** De panels van de Object-tab hebben geen eigen `poll()`, en Blender roept een later toegevoegde `poll()` niet aan (`rna_ui.cc`). De motor registreert die panels daarom één keer opnieuw met een `poll()` die eerst kijkt of het panel ontgrendeld is; bij afsluiten gaat alles terug [Zeker, getest]. Welk deel na een splitsing nieuw is, volgt uit de broncode (factor ≤ 0,5: onder), niet uit de posities.
**Reden:** De Object-tab heeft ruim tien panels, waaronder *Relations* met een Parent-veld (H12) en *Visibility*. Eén nieuw ding per stap betekent: eerst alleen Transform.
**Restrisico:** rechtsklik op een getalveld opent Blenders eigen contextmenu met o.a. *Insert Keyframe* (zoals D-26).

### D-42 H12 en H13: Shift-klik, Ctrl+P, Alt+P en M; Collections vanuit het beeld
**Status:** Genomen
**Keuze:** Meerdere objecten selecteren met Shift-klik (eigen stap), ouder maken met Ctrl+P ▸ Object, losmaken met Alt+P, en Collections maken met M ▸ New Collection. Slepen in de Outliner blijft dicht.
**Reden:** Ctrl+P en M zijn de wegen die in tutorials gebruikt worden. Slepen in de Outliner maakt ongemerkt ouder-kindrelaties of verplaatst naar een collection; dat is lastig te volgen voor een beginner.

### D-43 Fase-projecten beginnen in een lege wereld
**Status:** Genomen
**Keuze:** Een stap met `nieuwe_scene: leeg` maakt de scene leeg zonder de beginscene terug te zetten. Het fase-project van H13 (sneeuwpop) gebruikt dit.
**Reden:** Bij een eigen ontwerp horen geen restanten uit de oefenstappen in beeld; die maakten de voortgangskaart rommelig.

### D-44 Edit Mode: eigen knoppen in de header, geen modusmenu
**Status:** Genomen (Bouwfase 2, blok D)
**Keuze:** Edit Mode gaat open met Tab én twee knoppen in de header (*Object Mode*, *Edit Mode*). Blenders modusmenu (met Sculpt, Vertex Paint, Weight Paint enz.) blijft dicht. In Edit Mode tonen drie knopjes de Select Mode; X-Ray krijgt een eigen knop en Alt+Z.
**Reden:** Het modusmenu zou in één klik zes modi openzetten die pas veel later aan bod komen. Zonder actieve mesh kent `object.mode_set` alleen *Object Mode*; dan zijn de knoppen grijs.
**Ook:** voordat de motor objecten vervangt (nieuw hoofdstuk, verse scene, vrij spelen), zet hij de student terug in Object Mode. Een object weggooien terwijl het in Edit Mode is, is riskant.

### D-45 Mesh-controles lezen de editor-mesh
**Status:** Genomen
**Keuze:** Predicaten over vertices, edges en faces lezen in Edit Mode de bmesh van de editor (`bmesh.from_edit_mesh`), in Object Mode de mesh zelf. Meshes boven 50.000 vertices worden niet per tik gemeten.
**Reden:** In Edit Mode staat de echte toestand niet in `obj.data` tot je Edit Mode verlaat; de student moet niet eerst Tab hoeven drukken om een stap te halen.

### D-46 Interface-elementen die alleen in één hoofdstuk gelden
**Status:** Genomen (Bouwfase 2, blok E)
**Keuze:** Een item in het UI-register mag `alleen_in: [hoofdstuk-ID]` hebben. De rood-blauwe *Face Orientation*-overlay staat alleen in H21 aan.
**Reden:** Een ontgrendeld element blijft normaal open. Face Orientation zou dan elk later model rood en blauw kleuren, ook bij materialen en renderen.

### D-47 Modifiers en het rechtsklikmenu: gefilterde Blender-menu's
**Status:** Genomen
**Keuze:** *Add Modifier* (`OBJECT_MT_modifier_add`) en het rechtsklikmenu in Object Mode (`VIEW3D_MT_object_context_menu`) tonen alleen ontgrendelde items: Subdivision Surface (H22), Mirror (H23), Shade Smooth/Flat (H22). Menu-items kunnen eigenschappen meekrijgen (bijv. `type: SUBSURF`).
**Reden:** Het echte menu heeft tientallen modifiers en het rechtsklikmenu tientallen opdrachten. Zoeken door te typen werkt alleen binnen het gefilterde menu [Zeker, getest].

### D-48 Eerste animatie wordt H28 (was H27b)
**Status:** Genomen (Bouwfase 2, blok F)
**Keuze:** Het hoofdstuk *Eerste animatie* (D-20) heeft nummer 28. De hoofdstukken van leerfase 5 en verder schuiven één nummer op (materialen begint bij H29).
**Reden:** Hoofdstuknummers zijn hele getallen (sortering, voortgangskaart "H28"). Een "27b" zou in de motor een uitzondering vragen voor één hoofdstuk.

### D-49 Renders en video's komen vanzelf in Afbeeldingen\Axionomy
**Status:** Genomen
**Keuze:** Een hoofdstuk kan render-instellingen meegeven (`render: {procent, eind_frame, video}`). De uitvoermap staat dan op `Afbeeldingen\Axionomy`, naast de voortgangskaarten; een video wordt MP4 (H.264). H27 leert zelf bewaren via *Image ▸ Save As*; in H28 bewaart Ctrl+F12 de video vanzelf.
**Reden:** Studenten leveren in via Canvas (antwoord vraag 4). Eén vaste map maakt dat eenvoudig, en de Output-tab (formaat, codec, map) is te veel voor een eerste animatie. 50% resolutie en 48 frames houden renderen kort op een laptop.

### D-50 Het render-venster is gewoon Blender (restrisico)
**Status:** Genomen
**Keuze:** F12 opent Blenders eigen render-venster (Image Editor). Daarin zijn de menu's (View, Image) volledig open; sneltoetsen blijven dicht door de whitelist.
**Reden:** *Image ▸ Save As* is wat een student in elke tutorial ziet en nodig heeft. Het venster filteren zou veel werk zijn voor weinig risico: het bevat geen modelleer- of scenefuncties.

### D-51 De Material-tab krijgt eigen panels
**Status:** Genomen (Bouwfase 3, blok A)
**Keuze:** De Material-tab toont twee panels van het leerpad: de materiaalkeuze (Blenders eigen `template_ID`: lijst, naam en New) en *Surface* met alleen de ontgrendelde invoer van de Principled BSDF (H29 Base Color, H30 Metallic en Roughness). Een gekoppelde invoer toont waar hij vandaan komt (bijv. *Image Texture*). Andere shaders (bijv. Emission) tonen al hun invoer. Blenders eigen materiaalpanels blijven dicht via het panelfilter (D-41). Nieuw mechanisme in het UI-register: `invoer`.
**Reden:** Blenders Surface-panel toont alle 30 invoeren van de Principled BSDF tegelijk, plus zeven uitklapblokken. In de Shader Editor (H31) ziet de student de hele node wél; dan kent de student de drie belangrijkste al.

### D-52 Zoeklijst na een losgelaten lijn in de Shader Editor (restrisico)
**Status:** Genomen, ter beoordeling bij de speeltest
**Keuze:** Een nieuwe lijn die je in lege ruimte loslaat, opent Blenders *link-drag-search*: een zoeklijst met álle passende nodes [Zeker, gemeten]. Die lijst tekent Blender in C, niet via `NODE_MT_add`, dus het menufilter werkt er niet op. We accepteren dit als restrisico (zoals D-26 en D-50); de tekst van H31 zegt: "Komt er een lange lijst? Druk dan op Esc." Een bestaande lijn losslepen opent de lijst niet [Zeker, gemeten].
**Alternatief:** de motor haalt nodes weg die nog niet ontgrendeld zijn, met een melding. Dat voorkomt verrassingen, maar gooit ook iets weg wat de student net zelf deed. Kevin kiest na de speeltest.

### D-53 De bestandskiezer krijgt eigen sneltoetsen (H27)
**Status:** Genomen
**Keuze:** Vanaf H27 (*Image ▸ Save As*) werken in Blenders bestandskiezer: aanwijzen, klikken, dubbelklikken (map openen, bestand kiezen), scrollen, Enter en Esc. Verwijderen, hernoemen en nieuwe mappen blijven dicht. Ook scrollen in de Outliner en de Properties-editor (wiel en schuifbalk) gaat nu open, met de Outliner (H10).
**Reden:** De hint van H27 vroeg om dubbelklikken op de map Axionomy, maar de whitelist liet dat niet toe: een student was daar vastgelopen. Ook Esc (annuleren) en Enter werkten niet: die staan in Blenders Screen-keymap. Scrollen was nog niet nodig, maar wordt dat bij langere lijsten wel. Gevonden bij het ontwerpen van H32 (*Open* in een Image Texture).

### D-54 Textures staan in Afbeeldingen\Axionomy\Textures
**Status:** Genomen
**Keuze:** Een hoofdstuk met een map `textures/` (H32: `hout.png`, `tegels.png`) kopieert die bij de start naar *Afbeeldingen\Axionomy\Textures*. Een bestand dat er al staat, blijft staan. *Open* in een Image Texture-node begint in die map (`filepaths.texture_directory`; [Zeker, gemeten]). De textures maakt `tools/textures/maak_textures.py` zelf (ruis en patronen), dus zonder download of licentievraag.
**Reden:** Eén vaste map naast de renders en voortgangskaarten (D-49). Studenten kunnen er ook hun eigen foto's in zetten.

### D-55 Demo's spelen op een leeg toneel
**Status:** Genomen
**Keuze:** Tijdens een demo zijn de objecten van de beginscene verborgen, behalve lampen, camera's en het decor (standaard `Floor`; een demo kan dat aanpassen met `d.decor`). Na de demo bouwt de motor de beginscene opnieuw op, zoals al gebeurde. *Herhaal* tijdens een demo ruimt eerst de vorige demo op.
**Reden:** Demo-objecten stonden vaak precies op de plek van een object uit de beginscene: in H28 bleef er een stilstaande bal naast de stuiterende staan, in H25 en H26 groeide de demokubus binnen de echte kubus. Herhaal tijdens een demo liet de oude demo-objecten staan.

### D-56 Elk hoofdstuk begint in Solid, tenzij het iets anders vraagt
**Status:** Genomen
**Keuze:** Bij het begin van een hoofdstuk zet de motor Viewport Shading op Solid, of op de `weergave` van het hoofdstuk (H30–H33: Material Preview). Samen met de andere beginwaarden (D-40, D-44).
**Reden:** In Solid toont Blender de *Viewport Display*-kleur, niet de Base Color: een materiaalhoofdstuk in Solid laat geen enkele kleur zien. Andersom moet een hoofdstuk niet in Rendered beginnen omdat een vorig hoofdstuk daar eindigde.

### D-57 De Shader Editor staat onder de viewport
**Status:** Genomen
**Keuze:** Vanaf H31 staat de Shader Editor tussen de viewport en de Timeline (42% van de hoogte van de viewport), zonder header, Toolbar en Sidebar. Nodes toevoegen gaat met Shift+A (gefilterd Add-menu, plat, zonder Blenders submenu's). Nieuwe meshes van de motor hebben een UV-map, zoals Blenders eigen vormen.
**Reden:** Zo ziet ook Blenders werkruimte *Shading* eruit. De header van de Shader Editor heeft menu's (View, Select, Add, Node) en keuzes die nog niet aan bod komen. Zonder UV-map toont een Image Texture één egale kleur.

### D-58 Timer-items TIMER0 en TIMER1 blijven altijd aan
**Status:** Genomen
**Keuze:** De whitelist laat keymap-items op TIMER0 en TIMER1 altijd aan, en de audit telt ze niet mee. Het gaat om `screen.animation_step` (de frames laten lopen tijdens het afspelen), `view2d.smoothview` en `view3d.smoothview` (vloeiend naar een nieuw beeld, bijv. Home) en `file.smoothscroll`. Andere timers blijven dicht, zoals ze sinds het begin waren. Met `screen.region_blend` (TIMERREGION) aan zagen we een crash in `ED_area_init`; of die los staat van D-62 is niet bewezen [Waarschijnlijk niet], maar de timer is niet nodig.
**Reden:** Timers zijn geen invoer van de student, maar Blenders eigen motor. De whitelist zette ze uit. Gevolgen [Zeker, gemeten]: afspelen met de spatiebalk in H28 bleef op één frame staan (Blender meldde wel "speelt af"; de test keek alleen daarnaar), en Home in de Shader Editor deed niets, zodat de nodes piepklein bleven. De scenariotest van H28 controleert nu dat de frames echt doorlopen.

### D-59 Na elke opbouw van de scene meteen tekenen
**Status:** Genomen
**Keuze:** Na elke keer dat de motor de scene opnieuw opbouwt (nieuw hoofdstuk, einde demo, verse scene, vrij spelen) volgen een undo-stap én meteen een tekenronde van het venster (`scene.na_opbouw`).
**Reden:** De Outliner bouwt zijn regels pas opnieuw op als hij tekent. Een klik in de Outliner tussen het weggooien van de objecten en de volgende tekenronde liet Blender crashen: de regel wees nog naar het weggegooide object [Zeker, gemeten: EXCEPTION_ACCESS_VIOLATION in `BKE_scene_object_base_flag_sync_from_base`, via `outliner.item_activate`]. De test klikte snel genoeg om dat te raken; een student kan het raken door precies bij het einde van een demo in de Outliner te klikken.

### D-60 Eigen stem: Kevin spreekt in via een lokale website
**Status:** Genomen door Kevin (3-11-2026). Dit is de stemkeuze uit D-28; de TTS-pipeline in `tools/stem` is niet meer nodig voor het eindproduct, maar blijft staan.
**Keuze:** `tools\inspreken\Inspreken.bat` start een website op deze pc. Die toont alle zinnen uit de lessen; **Spatie** neemt op, **Enter** stopt en gaat door. Elke opname wordt meteen schoongemaakt (toetsklik en stilte eraf, even hard als de rest), als Ogg Opus in `lessen/<hoofdstuk>/audio/` gezet en in `index.json` geregistreerd, zodat de lesmotor hem bij de volgende start afspeelt. Voor iemand anders maakt de site een los HTML-bestand met de zinnen van een paar hoofdstukken; die spreekt in en stuurt een zip terug, die Kevin op de site toevoegt.
**Waarom lokaal:** gehoste pagina's mogen in deze omgeving de microfoon niet gebruiken, en audio is daar geen toegestane upload [Zeker, de lijst met mogelijkheden gelezen]. Lokaal is er ook geen account of limiet nodig, en stemopnames gaan de deur niet uit. Geen installatie: de server draait in Blenders eigen Python, die ook Opus kan maken.
**Hoe het blijft kloppen:** een zin is herkenbaar aan de hash van zijn tekst. Verandert een tekst, dan staat de zin weer open en verdwijnt de oude opname uit de les (de ruwe opname blijft bewaard in `tools/inspreken/opnames/`, buiten git). Dezelfde zin in meer hoofdstukken hoeft maar één keer. Nieuwe hoofdstukken verschijnen vanzelf op de site.

### D-61 Knop Hoofdstukken: springen geeft precies de interface van dat hoofdstuk
**Status:** Genomen (op verzoek van Kevin)
**Keuze:** In de leerpadbalk staat de knop *Hoofdstukken*: alle hoofdstukken per leerfase, altijd beschikbaar. Springen zet de interface op wat een student daar hoort te kennen, vooruit én terug. Afgeronde hoofdstukken blijven afgerond; een sprong rondt niets af. *Vorig hoofdstuk* en *Herhaling* werken als voorheen (wat je al kon, blijft open).
**Reden:** Vooruit zonder de eerdere knoppen loopt vast (bijv. H20 zonder Edit Mode). Terug met alles open laat niet zien wat een student daar ziet, en dat is juist waarvoor Kevin de knop wil.
**Open vraag voor Kevin:** de knop staat er nu ook voor studenten. Die kunnen dus hoofdstukken overslaan. Wil je dat niet, dan is een docentenversie een kleine aanpassing.

### D-62 Tijdens een operator in Edit Mode leest de motor de mesh niet
**Status:** Genomen
**Keuze:** Terwijl een operator loopt (bijv. G) en het actieve object niet in Object Mode staat, slaat de motor de controles van de stap over. Hij gaat ook niet door naar de volgende stap zolang er een operator loopt.
**Reden:** Python-toegang tot een bmesh voegt een hulplaag toe en haalt die weer weg, waardoor Blender de gegevens van alle elementen verplaatst. Een lopende transform wijst dan naar vrijgegeven geheugen. Bij G in de UV Editor gaf dat een crash [Zeker, gemeten: `BM_data_layer_add` vanuit een timer, en daarna vervuild geheugen]. Een stap wordt toch pas afgerond als de operator klaar is (D-29), dus er gaat niets verloren.

### D-63 Twee talen: Nederlands en Engels, per student te kiezen
**Status:** Genomen (op verzoek van Kevin). Open: de Engelse stem. Dat blijft Kevins keuze; de inspreeksite is er klaar voor. Tot die tijd is de Engelse versie alleen tekst.
**Keuze:** Een menu met de wereldbol rechts in de leerpadbalk, en knoppen in de naamvraag bij de eerste start. De keuze staat in de voortgang (`taal`). Blender zelf blijft Engels, net als in de Nederlandse versie.
**Hoe het is opgebouwd:**
- Nederlands blijft de brontaal. De lessen zelf (`les.yaml`) zijn taalloos op de namen na.
- Elk hoofdstuk heeft `teksten.en.yaml` met dezelfde sleutels, plus `_les` (titel, leerdoel), `_links` (titels van herhaling en verdieping) en `_namen`. De validator eist dat er niets ontbreekt.
- `_namen` vervangt objectnamen in de scene én in de controles, bijv. Doos/Box. Een student typt of zoekt die naam, dus hij moet in de uitleg, het beeld en de controle hetzelfde zijn.
- Knoppen en meldingen staan in `leerpad/engine/taal.py`: `T("Verder")` geeft Next. Onbekende teksten blijven Nederlands in plaats van dat er iets stukgaat.
- Opnames horen bij de tekst (hash), dus elke taal heeft eigen audio: `audio/index.<taal>.json`. Een Nederlandse stem onder Engelse tekst kan zo niet.
**Wisselen tijdens een hoofdstuk:** de tekst wisselt meteen en de stap en de scene blijven staan. Heeft het hoofdstuk vertaalde objectnamen, dan past de scene niet meer bij de controles en begint het hoofdstuk opnieuw bij stap 1. Dat is de eenvoudigste regel die altijd klopt [Zeker, getest, ook vanuit Edit Mode].
**Textures:** H32 en H37 noemen in het Engels `wood.png` en `tiles.png`. Beide namen staan in de Textures-map, want een student die de Engelse tekst leest, moet precies dat bestand zien.

### D-64 Het gereedschapsfilter laat de kwast door
**Status:** Genomen
**Keuze:** In Sculpt Mode staat alleen `builtin.brush` in de Toolbar; de asset shelf is altijd dicht en de object-pijlen staan uit. Kwasten kiest de student met Shift+spatie, V of G.
**Reden:** Blender start een tool via `tools_from_context`, en daar zit ons filter op. Stond de kwast er niet in, dan had de tool geen runtime en weigerde `sculpt.brush_stroke` elke streek [Zeker, gemeten: poll False, na de reparatie True]. De shelf bedekte de onderste regel van de ondertitel, en de pijlen pakten een streek in het midden van het object af [Zeker, schermafdrukken].
**Let op voor later:** bij elke nieuwe modus met een eigen tool moet die tool door het filter, ook als hij niet zichtbaar hoeft.

### D-65 Retopologie is hier automatisch
**Status:** Genomen. Kevin kan dit nog aanpassen.
**Keuze:** H46 leert Decimate, Remesh en Apply, en zegt in de demo dat makers het voor belangrijke figuren ook met de hand doen. Vlakken met de hand overtrekken (snapping, Poly Build) zit er niet in.
**Reden:** Met de hand retopologiseren vraagt snapping, Poly Build, loop-tools en veel oefentijd, en dat past niet in één hoofdstuk met één nieuw element per stap. Het doel "weet dat te veel vlakken zwaar is en kan dat oplossen" wordt wel gehaald. De link naar de handleiding staat bij Verdieping.


### D-66 De knop Export staat in de leerpadbalk
**Status:** Genomen
**Keuze:** In H60 komt rechts in de balk de knop Export, met glTF, FBX en OBJ. Hij opent Blenders eigen export-vensters, met de map Afbeeldingen\Axionomy al ingevuld.
**Reden:** De balk vervangt de Topbar (D-05), dus File ▸ Export bestaat hier niet. Een eigen knop is de kleinste oplossing, en in de echte Blender vindt een student het daarna zo terug. De map staat al goed, zodat het bestand op dezelfde plek belandt als de renders voor Canvas.

### D-67 Cycles kan niet per ongeluk uren duren
**Status:** Genomen
**Keuze:** Bij het begin van elk hoofdstuk gaat de engine terug naar Eevee, en Cycles krijgt hooguit 128 samples en een tijdslimiet van een minuut per beeld. De lessen laten de student de samples daarna verder verlagen.
**Reden:** Blenders standaard is 4096 samples zonder tijdslimiet. Een student die het getal vergeet, zou op een laptop lang vastzitten [Waarschijnlijk: gemeten alleen op deze pc, 64 samples op 50% resolutie ging vlot]. De limiet is geen beperking voor later werk: wie de tijdslimiet wil veranderen, kan dat in dezelfde tab.

### D-68 Compositor en Video Editor zonder header
**Status:** Genomen
**Keuze:** De Compositor krijgt bij het begin van H58 meteen het schema dat de knop New zou maken. De Video Editor krijgt de scene als `sequencer_scene` van de werkruimte en toont frames in plaats van tijdcode.
**Reden:** De knop New en de scenekeuze staan in de header, en die blijft dicht (zoals bij de andere editors). Zonder `sequencer_scene` weigert Blender 5 elke handeling in de Video Editor [Zeker, gemeten: "Context missing sequencer scene"]. Frames sluiten aan op de Timeline, die de student al kent.

### D-70 Creatieve opdracht aan het eind van elk hoofdstuk, alleen formatief
**Status:** Genomen (op verzoek van Kevin: "alleen formatief", "bouw helemaal af"). Voorlopig: de precieze vorm kan na de eerste playtest veranderen.
**Keuze:** Na de terugblik volgt een creatieve opdracht met de knoppen Geef me een tip, Herhaal opdracht en Volgend hoofdstuk. Het hoofdstuk is dan al af en de student kan altijd verder. Eerst kijkt de motor naar de scene. Is daar niets mis en is het AI-pakket er, dan kijkt een klein model mee. De tips zijn vaste teksten van een mens, in twee talen, en kunnen ingesproken worden. Het werk wordt bewaard in Afbeeldingen\Axionomy\Eigen werk.
**Reden:** Docenten beoordelen elders; dit is voor het eigen leren van de student. Vaste tips kunnen vooraf worden nagelezen, een model dat zelf schrijft niet (gemeten: Gemma 4 E2B gaf onware zinnen). Niets gaat naar de voortgang of de voortgangskaart.
**Scenariotests:** `draai_gui.ps1` zet `LEERPAD_GEEN_CREATIEF=1`, behalve voor `gui_creatief*`. De hoofdstuktests lopen dus door; `gui_creatief.py` test de hele weg en alle hoofdstukken.

### D-71 Model: imajev 2B, als los pakket, kiest ja of nee en schrijft niets
**Status:** Voorlopige keuze, op verzoek van Kevin doorgebouwd. Het model blijft Kevins beslissing en is met `ai/ai.json` te vervangen. Dit past de eis "geen live AI-afhankelijkheid" aan: het model is optioneel, lokaal en zonder internet, en alles werkt zonder.
**Keuze:** imajev 2B Q4_K_M met mmproj (Apache-2.0, samen 1,9 GB), gewone llama-server op de CPU, beeld van 480 x 360 uit de viewport in de kijkrichting van de student en passend om het werk. Elke vraag is één rekenstap. Pas bij een kans op nee van 0,7 of hoger geeft het model een tip.
**Gemeten op 20 testscènes** (zelf gemaakt, geen studentenwerk; grens gekozen op dezelfde scènes, dus iets te gunstig):
- Gemma 4 E2B: tip kiezen 29 van 60, gokken ±21, en onware zinnen in eigen tekst.
- imajev 2B op renders van 720 x 540: 81 van 88 ja/nee-vragen, 17 van 20 tips via vaste regels. imajev 4B: 78 van 88, 16 van 20, en bijna twee keer zo groot.
- imajev 2B via de echte route: 78 van 88 vragen, 16 van 20 tips; met de controles op de scene erbij 19 van 20 (berekend: materiaal en textuur uit de scene).
- Op de CPU met 4 threads op een Core Ultra 9 285K: 2,35 s per vraag bij 480 x 360, 5,5 s bij 720 x 540. Piek 2,4 tot 3,0 GB. Een studentenlaptop is nog niet gemeten; daarvoor is `Meet-snelheid.bat`.
**Niet gekozen:** de grote JEV-modellen (18 en 52 GB), Jevling E2B (eigen llama.cpp-tak nodig, de gewone geeft stil foute kansen), de gesloten Jev van TypeSafe (internet).
**Open voor Kevin:** advies van de privacyfunctionaris (AI Act bijlage III 3(b), en de kaart van imajev sluit beslissingen over mensen zonder menselijke controle uit).

### D-72 Zelf trainen kan, en is voorlopig niet nodig
**Status:** Onderzocht (op vraag van Kevin), niet in het product.
**Gemeten:** Blender maakte 930 renders met de antwoorden uit de bouw, in ongeveer 5 minuten. Kleine laagjes op het gemiddelde van de verborgen toestand van imajev 2B, met alleen numpy getraind in minder dan een minuut, samen 1,1 MB, zonder extra download, met één rekenstap per render in plaats van één per vraag.
- Op Eevee-renders van 480 x 360: 81 van 88 vragen en 18 van 20 tips (imajev zelf op dezelfde beelden: 80 van 88 en 15 van 20).
- Op viewport-beelden uit de echte route: 74 van 88 vragen en 14 van 20 tips (imajev zelf: 78 van 88 en 16 van 20). De trainingsbeelden moeten dus lijken op wat het model straks ziet.
**Reden om het niet te gebruiken:** Op de echte route is het niet beter, en elke opdracht heeft dan een eigen generator nodig. imajev beantwoordt elke nieuwe vraag zonder training.
**Wanneer wel:** als een echte studentenlaptop te traag blijkt (één rekenstap per tip is tot vijf keer sneller), of als echt studentenwerk tegenvalt. Dan is er eerst een testset van echte renders nodig; die heeft alleen Kevin. De training moet dan ook viewport-beelden gebruiken.

### D-73 De AI-server draait los van Blender en mag nooit iets blokkeren
**Status:** Genomen.
**Keuze:** Blender start `llama-server` pas bij de eerste vraag, op lage prioriteit, alleen bereikbaar op 127.0.0.1 en op een vrije poort. Vragen lopen in een eigen thread; de student kan doorwerken. Na 5 minuten zonder vraag gaat het model uit het geheugen. Een job object laat de server ook stoppen als Blender crasht (geen adminrechten nodig). Bij minder dan 3 GB vrij of een fout krijgt de student een vraag om zelf te kijken. Een hangende verbinding wordt opnieuw geprobeerd (gemeten: WinError 10060).
**Reden:** Geen admin, geen registry, niets buiten de pakketmap en de gebruikersmap. De lesmotor mag nooit afhangen van het model.

### D-74 Verdieping per onderwerp, los van de leerlijn
**Status:** Proef in H17, H26 en H41, op verzoek van Kevin ("Ja, werk uit"). Na de proef met studenten beslist Kevin of en hoe dit verder gaat.
**Keuze:** Een vaste knop Verdieping in de leerpadbalk, met de verdiepingen van elk hoofdstuk waar de student aan begonnen is. Vier soorten: meer gereedschap, workflow, best practice en inspiratie. Een verdieping is een mini-hoofdstuk in hetzelfde formaat, in `lessen/<hoofdstuk>/verdieping/<naam>/`. De proef heeft 11 stukken van 4 tot 8 minuten.
**Reden:** Kevin wil dat een student na elk hoofdstuk kan kiezen tussen dieper ingaan en doorgaan. Niet alles past in de leerlijn, en workflows en voorbeelden zijn juist wat een onderwerp leuk maakt. Hetzelfde formaat geeft meteen hints, controles, stem, vertaling en de inspreeksite.
**Regels die de leerlijn beschermen:**
- Geen enkel hoofdstuk rekent op een verdieping.
- Wat een verdieping openzet, staat alleen tijdens die verdieping open. `voortgang["huidig"]` blijft op de leerlijn staan.
- Terug brengt de student precies terug: stap of creatieve opdracht, eigen scene en interface.
- De voortgang houdt verdiepingen apart bij. Ze tellen niet mee voor het afronden van een hoofdstuk en staan niet op de voortgangskaart.
**Eigen keuzes die Kevin kan terugdraaien:** de knop staat er altijd, niet alleen na een hoofdstuk, zodat later terugkomen kan; voorbeeldscenes zijn zelf gebouwd; niets op de voortgangskaart.
**Open voor Kevin:** de inhoud nakijken (workflows en best practices zijn door Claude geschreven, nog niet door een docent gelezen), en of het aantal gedane verdiepingen zichtbaar moet worden voor de docent.

### D-75 Alles om verder te bouwen staat op GitHub; grote bestanden als bijlage, niet in git
**Status:** Genomen (op verzoek van Kevin: "alles wat je nodig hebt om te blijven developen").
**Keuze:** Code, lessen, documentatie en werkafspraken (`CLAUDE.md`) staan in git. Blender en het AI-pakket niet: `Zet-Op.bat` haalt ze op bij hun bron en controleert elk bestand met de SHA-256 uit `tools/opzet/bestanden.json`. Een eigen kopie staat als bijlagen in de privé-release `dev-bestanden`; daarop valt het script terug als een bron verdwijnt.
**Reden:** Een bestand in git mag niet groter zijn dan 100 MB, en Blender en het model zouden de repo bij elke kloon 2,4 GB zwaarder maken. Git LFS heeft een beperkt gratis tegoed voor opslag en verkeer. Een release kent die grens van 100 MB niet (tot 2 GB per bestand) en houdt de repo klein. Het model komt van een derde; die kan het weghalen, dus een eigen kopie is nodig. De licenties staan dat toe (Blender GPL, llama.cpp MIT, imajev Apache-2.0).
**Niet meegenomen:** meetresultaten, stemproef-modellen, Blender-broncode. Zie `docs/10-verder-bouwen.md`.

### D-76 De naam is Axionomy, overal
**Status:** Genomen door Kevin (5-11-2026): de oude naam moet overal weg. Beantwoordt de naamvraag uit PLAN (vraag 10).
**Keuze:** Het pakket heet overal Axionomy: de repo `mediavormgever-3D/Axionomy`, de app-template `Axionomy`, de gebruikersmap `%APPDATA%\Axionomy`, de beelden in `Afbeeldingen\Axionomy`, de zips `Axionomy-<versie>.zip` en `Axionomy-AI-pakket-<versie>.zip`, en alle teksten in de lessen. Ook oude beslissingen, rapporten en de changelog zijn aangepast; de vorige naam staat alleen nog in de git-geschiedenis.
**Gevolgen:**
- Voortgang en eigen werk van versie 1.0.0 staan in de oude gebruikersmap en komen niet mee. Er is nog geen speelronde met studenten geweest, dus er is geen overzetscript.
- De zip 1.0.0 op GitHub Releases is onder de vorige naam gebouwd. De volgende zip maak je met `tools\zip\Maak-Zip.bat`.
- De inspreeksite en de stemtestpagina bewaren hun gegevens in de browser onder een nieuwe sleutel. Wat daar al stond, toont de pagina niet meer. Een meeneembestand dat al verstuurd is, houdt zijn eigen sleutel en werkt gewoon.
- De uitspraak in `tools/stem/lexicon.yaml` ("Aksie-onnomie") is een gok. Het oor beslist, zoals bij de andere termen.

### D-77 Nummering opnieuw vanaf 0.1.0; 1.0.0 alleen met akkoord van Kevin
**Status:** Genomen door Kevin (5-11-2026).
**Keuze:** De versie gaat terug naar 0.1.0; daarvandaan bouwen we verder. Kleine, incrementele update: het laatste cijfer +1 (0.1.1, 0.1.2, …). Grotere update: het middelste cijfer +1 en het laatste weer 0 (0.2.0), tot en met 0.99. De eerste echte release is 1.0.0, en die keurt Kevin goed. Het nummer staat alleen in `leerpad/__init__.py` (`VERSIE`); de zip, het AI-pakket en de release lezen het daar.
**Gevolgen:**
- De versies van vóór 5 november, tot en met 1.0.0, zijn vervallen. In `CHANGELOG.md` staan ze onder "Eerdere nummering", met het voorvoegsel `oud-`.
- Op GitHub staan nog de tag en de release `v1.0.0` uit de oude nummering. Die moeten weg of een andere naam krijgen vóór de echte 1.0.0, en tot die tijd toont GitHub ze als nieuwste release. Open bij Kevin.
- Een nieuw nummer hoort bij een afgerond stuk werk dat naar GitHub gaat, niet bij elke commit (bevestigd door Kevin, 5-11-2026).

### D-78 Feedback in het spel, alleen in een testversie
**Status:** Genomen door Kevin (5-11-2026): een testversie waarin testers opmerkingen achterlaten die in één bestand naar hem gaan; alleen in de testversie.
**Keuze:** Een knop Feedback rechts in de leerpadbalk, alleen als `testversie.txt` in de pakketmap staat (`Maak-Testzip.bat`) of `LEERPAD_TESTVERSIE=1`. Een opmerking is een json met hoofdstuk, stap (ook de controle `klaar_als` en of die op dat moment waar was), de objecten in de scene, versie, taal en systeem, plus een schermafdruk van het hele venster op het moment van klikken. *Feedback versturen* maakt er één zip van in `Afbeeldingen\Axionomy\Feedback`; wat in de zip zit, gaat naar `verstuurd/`. `tools/testfeedback/lees_feedback.py` maakt van zips één overzicht.
**Reden:** De eerste testronde op GitHub (12 issues) liet zien dat testers zelf moeten opschrijven waar ze zijn ("H07 stap 4 van 6"), en een melding als #7 was daardoor niet te herleiden. Met de stap, de controle en de scene erbij is een melding meteen na te spelen. Een zip mailen kan iedere tester, ook zonder GitHub-account.
**Grenzen:** Geen internet; alleen schrijven in `Afbeeldingen\Axionomy`. De voortgang verandert niet. De naam uit de naamvraag gaat mee, zodat Kevin weet van wie een zip is; studenten krijgen deze knop niet.

### D-79 Comic Con-editie: een aparte app-template naast Axionomy, geen eigen Blender-build
**Status:** Genomen (6-11-2026), op de branch `comiccon`. Kevin vroeg om "een uitgeklede Axionomy of een zelf gestripte Blender".
**Keuze:** Een tweede app-template `AxionomyComicCon` met een eigen Python-pakket `comiccon/`, gestart met `Start-ComicCon.bat`. Zelfde Blender 5.2.3 uit `app/blender`, zelfde technieken als de lesmotor (Topbar vervangen, Properties-panels via poll() verbergen, sneltoetsen als whitelist, `window` in de context), maar zonder hoofdstukken, voortgang, stem of AI. `leerpad/` is niet veranderd. Gebruikersmap `%APPDATA%\Axionomy\ComicCon`, renders in `Afbeeldingen\Axionomy\Comic Con`: binnen de harde grenzen.
**Reden:** Een eigen Blender-build (C++) is Kevins beslissing en kost weken; de app-template geeft hetzelfde resultaat voor deze drie scènes [Zeker, getest in Blender 5.2.3]. Los van de lesmotor, zodat de beurs geen risico is voor Axionomy en andersom.
**Alternatief:** de Comic Con als hoofdstukken in de lesmotor. Die is gebouwd voor één nieuw ding per stap en voortgang per student; een bezoeker van vijf minuten past daar niet in.

### D-80 Opblazen is echte Cloth met Pressure, op een naam die per letter geremesht is
**Status:** Genomen.
**Keuze:** Tekst ▸ mesh ▸ Merge by Distance ▸ Voxel Remesh **per letter** ▸ Cloth met Pressure. Pressure loopt met keyframes van 0 naar de waarde van de bezoeker; kleine letters (lange naam) krijgen meer druk (`druk_schaal`). Elk frame afspelen (`sync_mode = 'NONE'`); na een wijziging terug naar frame 1. Vóór de render: `ptcache.bake_all`, daarna weer vrijgeven.
**Reden:** Blender maakt van tekst losse voor-, achter- en zijvlakken; zonder lassen is een letter geen gesloten vorm, en Remesh per stukje gaf een ontploffende simulatie [Zeker, gemeten]. Eén Remesh over de hele naam plakte letters en de puntjes van de ë aan elkaar [Zeker, gemeten]. Met frames overslaan krijgt Cloth gaten [Waarschijnlijk]. Bakken zorgt dat het filmpje laat zien wat de viewport liet zien, ook als de tijdlijn nooit helemaal afgespeeld is [Waarschijnlijk].

### D-81 Render: plaatje van het hoogtepunt, dan het filmpje, dan afspelen
**Status:** Genomen.
**Keuze:** Na Render: physics bakken, plaatje (PNG) van het hoogtepunt, filmpje (MP4, H.264), en het filmpje in Blenders eigen speler (`render.play_rendered_anim`). Eevee, 1280×720, 24 samples; tijdens het renderen staat de viewport op Solid. Alles via Blenders gewone render-venster (zoals D-50).
**Reden:** Het plaatje is er binnen een paar seconden; het filmpje duurt langer. De bezoeker ziet dus snel iets, en daarna het filmpje met de confetti. De rendertijd op de laptop van de stand is niet gemeten [Giswerk]; `comiccon/instellingen.py` heeft twee knoppen om hem korter te maken.

### D-82 Scène 2 en 3: Comic (shading) en Film (licht en camera)
**Status:** Vervallen (19-11-2026, zie D-84). Kevin speelde ze en vond ze niets.
**Keuze:** Kevin vroeg om er twee te verzinnen. Scène 2 *Comic*: toon shading, een zwarte lijn met Solidify, een POW! en een tekstvak, als stripplaatje. Scène 3 *Film*: je naam als filmtitel; genre, camerabeweging, Key Light en mist, als trailer.
**Reden:** Samen met physics laten ze drie verschillende vakgebieden zien: simulatie, look development en licht/camera. Dat sluit aan bij beide richtingen (3D & Game Art, Art & Animation Design) [Giswerk: of het bezoekers aanspreekt, blijkt op de stand]. Comic past bij het publiek van de beurs. Elke scène heeft echte Blender-onderdelen die de bezoeker later in Axionomy terugziet.

### D-83 Fonts in de repo
**Status:** Genomen; bijgewerkt 19-11-2026 (Luckiest Guy weg met Comic, D-84).
**Keuze:** Titan One (OFL) en Anton (OFL) in `comiccon/fonts`, met hun licentie. Een naam mag alleen tekens bevatten uit `naam.TEKENS`: gemeten met fontTools toen ook Luckiest Guy meedeed, dus aan de veilige kant.
**Reden:** Blenders eigen letter is te dun om op te blazen of in blokken te hakken. Beide mogen worden meegeleverd.

### D-84 Comic Con: vijf scènes; Comic en Film eruit
**Status:** Genomen door Kevin (19-11-2026): "Opblazen leuk, die andere twee helemaal niet." Uit vier voorstellen koos hij alle vier. De stand krijgt een workstation met een RTX 5090.
**Keuze:** 1 Opblazen (Cloth), 2 Slopen (Rigid Body), 3 Desintegreren (Explode-modifier, particles, Force Fields), 4 Groeien (Geometry Nodes), 5 Vuur (Mantaflow). De bezoeker kiest zelf welke. Elke scène heeft vijf of zes stappen, een render (plaatje + filmpje) en een scenariotest `comiccon/tests/gui_<scène>.py`.
**Reden:** Kevin vond de simulatie leuk; vier van de vijf zijn nu simulaties met een zichtbare oorzaak en gevolg, en Groeien laat procedureel werken zien [Giswerk: of bezoekers het leuk vinden, blijkt op de stand].

### D-85 Slopen: de kogel is altijd Animated; letters los van elkaar; vloer zonder marge
**Status:** Genomen, alles gemeten in Blender 5.2.3 (`Willem-Jan`, kanonskogel, blokken op meer dan 1,6 m van de klap).
**Keuze:**
- De naam in hoofdletters, uit één laag van ± 500 blokken (`DOEL_CELLEN = 520`), elk een Rigid Body met *Start Deactivated*. Elke letter staat met de onderkant op de vloer; puntjes en accenten schuiven mee.
- De kogel is de hele tijd *Animated*: elk frame een keyframe op Location, en na de klap gaat hij even langzaam als de rest (de F-Curve van Speed). Zo raakt hij de naam altijd op frame 36.
- Tussen twee letters zit altijd een vakje ruimte, ook schuin. Per vakje weten we via de straal welk deel van de tekst het is.
- Vloer en decor hebben een collision margin van 0.
- De explosie is een Force Field met keyframes op Location (normaal 60 m onder de vloer), Max Distance 1,3 m.
**Reden:** Een keyframe op *Animated* (van de kogel of van blokken) of op Strength van een veld maakte de hele naam in één frame wakker, en dan zakken W, M en A (trapjes blokken) overal in: 397 van de 930 blokken al vóór de klap, of 144 van de 306 ver weg. Letters die elkaar met een hoekje raken, zijn voor Bullet één simulation island. Met de standaardmarge van 4 cm zitten de onderste blokken al in de vloer: Bullet duwde letters 6 tot 12 cm omhoog. Twee lagen (930 blokken) kostten 32 s voor 120 frames, één laag 9 s (Bullet gebruikt één kern).
**Gevolg:** De bezoeker kiest Scale in plaats van Mass: een Animated kogel heeft geen massa nodig.

### D-86 Desintegreren: Explode met een Blend-texture op Time; Remesh Sharp
**Status:** Genomen.
**Keuze:** De naam in Anton, met Remesh *Sharp* (octree 7, ± 28.000 vlakjes). Particle system *Stukjes* (Emit From Faces) met Explode en Solidify. Een Blend-texture (ORCO) met Influence ▸ Time bepaalt de volgorde: van links, rechts, boven of onder. Een tweede particle system (Stof) op een kopie met dezelfde mesh. In het materiaal loopt een gloeiende rand mee: Generated-coördinaten tegen een Value-node met keyframes.
**Reden:** Voxel Remesh maakte de letters rond. De Generated-coördinaten reizen met de scherven mee [Zeker, gezien in een render]. *Vanuit het midden* (Spherical met een omgekeerde Color Ramp) liep niet gelijk met het materiaal en is vervangen door *Van onder* [Zeker: het gat groeide veel langzamer dan de golf; waarom, weet ik niet]. Een Particle Texture Slot heeft in 5.2 geen *invert*.

### D-87 Groeien: Geometry Nodes, inputs via mod.properties.inputs
**Status:** Genomen.
**Keuze:** Distribute Points on Faces (niet op de achterkant) ▸ Instance on Points, met Rotate Rotation (de richting van het oppervlak plus Random Rotation) en Random Value voor de grootte; groei en golf hangen aan Scene Time. Vijf objecten: blokjes, munten, kristallen, bloemen, donuts. De grootte schaalt mee met de letterhoogte, de dichtheid andersom.
**Reden:** In Blender 5.2 zijn de inputs van een Geometry Nodes-modifier geen ID-properties meer: `mod["Socket_2"]` geeft een fout, het is `mod.properties.inputs.Socket_2.value` [Zeker]. Met willekeurige draaiing en een vaste grootte was een lange naam niet te lezen [Zeker, op de schermafdruk].

### D-88 Vuur: Mantaflow zelf opgebouwd, Replay-cache in de tijdelijke map
**Status:** Genomen.
**Keuze:** De naam is een Fluid Flow (Fire, Inflow, vanuit het oppervlak); een kubus is het Domain (Gas, Resolution Divisions `instellingen.VUUR_RESOLUTIE`, standaard 80). Cache: Replay, in `tempfile.gettempdir()` (via `Start-ComicCon.bat` is dat `%APPDATA%\Axionomy\ComicCon\tmp`), voor elke bezoeker een eigen map `comiccon_vuur_*`; bij het bouwen gaan oude mappen weg. De render rekent eerst alle frames door (`ptcache.bake_all` doet Mantaflow niet), dan plaatje en filmpje. De kleur komt van Blackbody Tint in een Principled Volume.
**Reden:** *Quick Smoke* faalt zonder echte venstercontext (het roept zelf andere operators aan). Resolutie 96 kostte 0,5 s per frame op de i9 [Zeker]; met 80 blijft het eerste afspelen te doen. Binnen de harde grenzen: niets buiten de gebruikersmap.

### D-89 Een eigen zip voor de Comic Con-stand, met de tests
**Status:** Genomen (19-11-2026). Kevin vroeg om de zip.
**Keuze:** `maak_zip.py --comiccon` maakt `dist/Axionomy-ComicCon-<versie>.zip`: `app/blender`, `comiccon/` met de map `tests`, de app-template `AxionomyComicCon`, `Start-ComicCon.bat` en `tools/zip/LEESMIJ-ComicCon.txt` als `LEESMIJ.txt`. Zonder `leerpad/`, `lessen/` en `Start.bat`. Alles behalve Blender komt uit de laatste commit (`git archive`), net als `--schoon`. De gewone zip voor studenten blijft zonder Comic Con (D-79).
**Reden:** `comiccon/` importeert niets uit de lesmotor [Zeker, gezocht in de code]. De tests gaan mee zodat je op de standcomputer met `comiccon/tests/Meet-Tijden.bat` kunt meten zonder git-checkout; ze draaien alleen als iemand dat bestand start.
