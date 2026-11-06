# Handleiding voor docenten

*Voor de vakgroep 3D. Zekerheidslabels: **[Zeker]** = gemeten of getest. **[Waarschijnlijk]** = afgeleid. **[Giswerk]** = niet getest.*

## 1. Wat dit is

Axionomy leert eerstejaars de echte Blender 5.2.3, in 60 hoofdstukken en 393 stappen. Bij de start zien ze een lege ruimte; elke stap zet precies één stuk interface of één nieuw concept aan. De uitleg is Nederlands of Engels; Blender zelf blijft Engels. Het draait offline op de laptop van de student, zonder installatie, adminrechten of account. De tests kijken naar wat er echt in de scene gebeurt, niet naar welke knop is ingedrukt.

Dit is geen vervanging van jullie lessen. Het leert de handelingen. Vormgeving, verhaal en beoordeling blijven bij jullie.

## 2. Uitrollen

**Via Canvas, OneDrive of de GitHub Release.** Studenten downloaden de zip (ongeveer 420 MB, uitgepakt ongeveer 1 GB) en volgen [de studentenhandleiding](07-handleiding-student.md). Windows waarschuwt bij de eerste start, omdat `Start.bat` niet digitaal ondertekend is. Dat staat in de handleiding.

**Op schoolcomputers met Ansible.** Pak de zip uit op een vaste plek, bijvoorbeeld `C:\Axionomy`, en zet een snelkoppeling naar `Start.bat` neer. De map zelf hoeft alleen leesbaar te zijn: alles wat verandert, komt in `%APPDATA%\Axionomy` van de ingelogde gebruiker en in diens map Afbeeldingen. Er komt niets in het register en een eigen Blender wordt niet aangeraakt. [Waarschijnlijk: de scheiding is getest, een uitrol met Ansible nog niet.]

**Testers.** Geef testers de testversie: `tools\zip\Maak-Testzip.bat` maakt `dist\Axionomy-<versie>-test.zip`. Daarin staat rechtsboven de knop **Feedback**: een opmerking met hoofdstuk, stap en schermafdruk, aan het eind als één zip te mailen. Studenten krijgen de gewone zip, zonder die knop (D-78). Meerdere zips samenvatten: `tools/testfeedback/lees_feedback.py`.

**Voor de eerste groep:** loop eerst [het testprotocol](09-testprotocol.md) na op een laptop zoals die van de studenten. Vooral de snelheid van de zware hoofdstukken is nog niet gemeten op zulke laptops.

**Bijwerken.** Pak de nieuwe versie uit naast of over de oude. De voortgang staat buiten de map en blijft dus bewaard. Een hoofdstuk dat er al stond en waarvan de stappen zijn veranderd, begint bij een student die er midden in zat op een geldige stap.

## 3. Voortgang en beoordelen

Na elk hoofdstuk maakt het pakket een voortgangskaart (PNG) in `Afbeeldingen\Axionomy`. De student levert die in via Canvas. Op de kaart staan naam, datum, hoofdstuk, leerdoel, tijd, stappen, hints en resets, de hoofdstukken die af zijn, en een beeld van de eindopdracht.

Zo lees je een kaart:

- **Hints en resets** zijn geen minpunten. Veel hints laten zien waar een student het lastig vond, en dat is bruikbaar om over te praten.
- **De naam typt de student zelf.** Het pakket controleert niets, en zonder inlog kan het dat ook niet. Een kaart bewijst dus niet wie er achter de laptop zat.
- **De knop Hoofdstukken laat studenten springen.** Een sprong rondt niets af: op de kaart zie je welke hoofdstukken echt af zijn. Wil je niet dat studenten kunnen overslaan, dan is een versie zonder die knop een kleine aanpassing (D-61, open vraag).

Renders en video's bewaren studenten zelf in dezelfde map.

## 4. De creatieve opdracht en het AI-pakket

Na de terugblik van elk hoofdstuk krijgt de student een creatieve opdracht: zelf iets maken, met een tip op verzoek. Dit is **alleen formatief**. Er is geen cijfer, er gaat niets naar de voortgang of de kaart, en Volgend hoofdstuk werkt altijd. Beoordelen doen jullie elders, in integrale opdrachten.

De tips komen van vaste controles op de scene. Optioneel kijkt er een klein lokaal model mee met het AI-pakket (een aparte zip van ongeveer 2 GB). Het hoofdpakket werkt daar niet van af, en het model schrijft zelf geen tekst: het kiest ja of nee op een vaste vraag, en de tip schreef een mens. Details en het schrijven van eigen opdrachten staan in [docs/06](06-creatieve-opdracht.md) en D-70 tot en met D-73.

**Nog te doen voor Kevin: het advies van de privacyfunctionaris vragen voordat het AI-pakket de klas in gaat.** Het beeld voor het model blijft op de laptop en wordt na gebruik gewist, maar die afweging is niet aan het pakket.

## 5. De stem

De teksten zijn er in twee talen; de stem nog niet. Elke zin wordt ingesproken op de inspreeksite (D-60):

1. Dubbelklik op `tools\inspreken\Inspreken.bat`. De site opent in de browser.
2. Kies de taal van de zinnen. **Spatie** neemt op, **Enter** stopt en gaat door, **P** luistert terug.
3. Elke opname wordt schoongemaakt en komt meteen in de juiste lesmap. De motor speelt hem af.

Iemand anders laten inspreken: maak op de site een meeneembestand, en voeg de zip die terugkomt weer toe. De ruwe opnames staan in `tools\inspreken\opnames\`, buiten git: maak daar zelf een reservekopie van. Een zin herken je aan de tekst: verandert de tekst, dan staat de zin weer open.

De site is getest met een kunstmatig signaal, nog niet met een echte microfoon. [Giswerk tot iemand het probeert.] Wie de Engelse teksten inspreekt, is nog een keuze.

## 6. Een tekst aanpassen

Teksten staan per hoofdstuk in `lessen/<hoofdstuk>/teksten.nl.yaml` en `teksten.en.yaml`. Eén zin is één ondertitel en straks één audiofragment. Volgorde: eerst waarom, dan hoe. Controleer daarna:

```bash
app/blender/5.2/python/bin/python.exe tools/valideer_lessen.py
```

De validator zegt het als een tekst ontbreekt, ook in de vertaling. De Engelse teksten zijn niet door een moedertaalspreker nagelezen; aanpassen kan gewoon in `teksten.en.yaml`.

## 7. Een hoofdstuk toevoegen

Een hoofdstuk is alleen data, op één uitzondering na: een nieuw soort controle vraagt een regel Python.

1. Maak `lessen/hNN-naam/` met `les.yaml`, `teksten.nl.yaml`, `teksten.en.yaml` en eventueel `demo.py`. Kijk naar een hoofdstuk dat erop lijkt.
2. In `les.yaml` staan de beginscene en de stappen. Elke stap noemt zijn tekst, wat er nieuw is (`nieuw`) en wanneer hij af is (`klaar_als`).
3. De didactische regels bewaakt de validator: hooguit één nieuw element per stap, een nieuw element nooit afronden met Verder, eerst waarom en dan hoe, en elk hoofdstuk eindigt met een eindopdracht en een terugblik.
4. Moet er een nieuw stuk interface open? Zet het in `lessen/_ui_register.yaml`: de naam, en welke sneltoetsen of panels erbij horen.
5. Zet het hoofdstuk in een leerfase in `lessen/_leerfasen.yaml`.
6. Schrijf een scenariotest in `leerpad/tests/`, met een startpunt uit `maak_voortgang.py`. Een test gebruikt echte muis en toetsen waar dat kan, en noemt wat hij direct zet.
7. Creatieve opdracht: zie [docs/06](06-creatieve-opdracht.md).

De indeling van de motor staat in [PLAN.md](../PLAN.md); alle keuzes met hun reden in [DECISIONS.md](../DECISIONS.md).

## 8. Bekende beperkingen

- **macOS:** nog niet gebouwd of getest. Het pakket is alleen voor Windows. Op deze pc is er geen Mac om het te testen.
- **De stem:** nog niet ingesproken (§5). Zonder opname blijft de tekst staan op leessnelheid.
- **Speelronde:** de hoofdstukken zijn automatisch getest, niet door studenten gespeeld. Of de uitleg werkt voor een beginner, kan een test niet zien. [Giswerk tot de eerste groep het doet.]
- **Snelheid op studentlaptops:** rook, water en Cycles zijn niet gemeten op zwakke laptops. Cycles heeft een limiet van een minuut per beeld (D-67).
- **Niet alles is gefilterd:** de tabs Physics, Particles, Render en Modifiers tonen Blenders eigen panels, dus meer dan de stap vraagt. Niets gaat stuk, maar een student ziet daar meer knoppen.
- **Zoeklijst bij nodes:** een lijn loslaten in lege ruimte opent een lijst met alle nodes (D-52).
- **De knop Hoofdstukken** staat er ook voor studenten (§3).
- **Licentie:** Blender is GPL; de lesmotor is GPL-3.0-or-later. Het pakket is geen product van de Blender Foundation.

## 9. Overzicht van de hoofdstukken

**Oriëntatie** (H01–H03)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 01 | De ruimte | 12 | Je weet dat 3D drie richtingen heeft (X, Y en Z), dat het grid de vloer is en waar de oorsprong is. Je kunt rondkijken met draaien, zoomen en schuiven. |
| 02 | De kubus | 10 | Je weet wat een object is (een ding met een eigen plek in de ruimte). Je kunt het selecteren en verplaatsen, ook precies langs één as. |
| 03 | Standpunten | 7 | Je kunt een object recht van voren, van opzij en van boven bekijken met de navigatie-gizmo, en je weet het verschil tussen perspectief en orthografisch. |

**Objecten** (H04–H13)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 04 | Draaien | 6 | Je kunt een object draaien met R, rond één as met R en X, Y of Z, en precies een aantal graden door het getal te typen. |
| 05 | Schalen | 6 | Je kunt een object groter en kleiner maken met S, langs één as met S en X, Y of Z, en met een exacte factor. |
| 06 | De Toolbar | 6 | Je kunt verplaatsen, draaien en schalen met het gereedschap in de Toolbar, als alternatief voor G, R en S. |
| 07 | Het draaipunt | 6 | Je weet wat de origin van een object is, je kunt de 3D Cursor plaatsen en je kunt kiezen rond welk punt Blender draait (Pivot Point). |
| 08 | Wereld en lokaal | 5 | Je weet dat een object eigen (lokale) assen heeft, en je kunt kiezen of je verplaatst langs de assen van de wereld (Global) of van het object (Local). |
| 09 | Meer vormen | 6 | Je kunt nieuwe objecten toevoegen met het Add-menu (Shift+A), ze dupliceren met Shift+D en verwijderen met X. |
| 10 | De Outliner | 5 | Je weet dat de Outliner alles in je scene als lijst laat zien. Je kunt daarin objecten selecteren, hernoemen en verbergen. |
| 11 | Exacte getallen | 7 | Je kunt de plek, draaiing en schaal van een object als getallen aflezen en precies intypen in de Properties-editor. |
| 12 | Ouders en kinderen | 7 | Je kunt meerdere objecten selecteren en een object aan een ander koppelen (Parent), zodat het meebeweegt. Je kunt die koppeling ook weer losmaken. |
| 13 | Groeperen | 5 | Je kunt objecten in mappen ordenen (Collections), een collection verbergen, en je bouwt een eigen figuur van basisvormen. |

**Mesh begrijpen** (H14–H23)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 14 | Waar bestaat een model uit? | 7 | Je weet dat een 3D-model bestaat uit punten (vertices), lijnen (edges) en vlakken (faces), en je kunt in Edit Mode punten selecteren. |
| 15 | Selecteren in Edit Mode | 6 | Je kunt in Edit Mode kiezen of je vertices, edges of faces selecteert, en je kunt met X-Ray door een model heen kijken. |
| 16 | Vervormen | 5 | Je kunt in Edit Mode vertices, edges en faces verplaatsen, draaien en schalen met G, R en S, en zo de vorm van een object veranderen. |
| 17 | Extruderen | 4 | Je kunt nieuwe vorm uit een bestaand vlak trekken met Extrude (E), ook precies een aantal meters. |
| 18 | Loop cuts | 4 | Je weet wat een edge loop is, en je kunt met Loop Cut (Ctrl+R) extra lijnen rond een model maken, ook meerdere tegelijk. |
| 19 | Insetten | 4 | Je kunt met Inset (I) een rand binnen een vlak maken, en met inset en extrude een holte maken, zoals een bak. |
| 20 | Bevelen | 5 | Je weet dat echte randen nooit messcherp zijn, en je kunt randen afronden met Bevel (Ctrl+B), met meer segmenten voor een rondere rand. |
| 21 | Normalen | 4 | Je weet dat elk vlak een binnen- en een buitenkant heeft (de normaal), je kunt zien welke kant buiten is, en je kunt verkeerde vlakken rechtzetten. |
| 22 | Modifiers | 6 | Je weet wat een modifier is (een bewerking die je model niet echt verandert en die je altijd kunt aanpassen), je kunt een Subdivision Surface toevoegen en instellen, en je kunt een model glad laten tekenen (Shade Smooth). |
| 23 | Spiegelen | 4 | Je kunt symmetrisch modelleren met de Mirror-modifier, en je maakt als fase-project een mok met alles wat je in Edit Mode hebt geleerd. |

**Kijken en licht** (H24–H28)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 24 | Viewport Shading | 6 | Je weet dat je de viewport op vier manieren kunt laten tekenen (Wireframe, Solid, Material Preview, Rendered) en wanneer je welke gebruikt. |
| 25 | De camera | 5 | Je weet dat de camera bepaalt wat er in een render komt, je kunt door de camera kijken, de brandpuntsafstand instellen en een object netjes in beeld zetten. |
| 26 | Licht | 5 | Je kent de soorten lampen (Point, Sun, Spot, Area) en je kunt de sterkte en kleur van licht instellen om een sfeer te maken. |
| 27 | Eerste render | 4 | Je kunt een afbeelding van je scene maken (renderen met F12) en die bewaren als bestand, om bijvoorbeeld in Canvas in te leveren. |
| 28 | Eerste animatie | 7 | Je weet dat een animatie bestaat uit beelden in de tijd (frames), je kunt keyframes zetten, je animatie afspelen en hem als video renderen. |

**Materialen** (H29–H33)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 29 | Wat is een materiaal | 6 | Je weet dat een materiaal bepaalt hoe het oppervlak van een object eruitziet. Je kunt een object een nieuw materiaal geven en de kleur (Base Color) instellen, en je bekijkt het resultaat in Material Preview. |
| 30 | Glans en metaal | 6 | Je weet wat Roughness (hoe ruw, dus hoe dof een oppervlak is) en Metallic (metaal of niet) doen, en je kunt ze instellen om plastic, rubber en metaal te maken. |
| 31 | De Shader Editor | 9 | Je weet dat een materiaal uit nodes bestaat die met lijnen aan elkaar zitten. Je kunt in de Shader Editor nodes kiezen, verslepen, verbinden en toevoegen. |
| 32 | Image Texture | 5 | Je weet dat je een afbeelding (een texture) op een object kunt leggen. Je kunt een Image Texture-node toevoegen, een afbeelding openen en die aan Base Color verbinden. |
| 33 | Procedurele textures | 8 | Je weet dat Blender zelf patronen kan uitrekenen (een procedurele texture), zonder afbeelding. Je kunt een Noise Texture via een Color Ramp aan Base Color verbinden en de schaal en de kleuren aanpassen. |

**UV-mapping** (H34–H37)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 34 | Waarom UV's | 6 | Je weet dat een afbeelding plat is en een model niet, en dat een UV-map vastlegt welk stukje afbeelding op welk vlak komt. Je kunt in de UV Editor zien waar een vlak op de afbeelding ligt. |
| 35 | Unwrap en de UV Editor | 6 | Je kunt een model automatisch laten uitvouwen (Smart UV Project) en de UV-vorm in de UV Editor verplaatsen en schalen. Je weet dat een kleinere UV-vorm een groter patroon op het model geeft. |
| 36 | Seams | 8 | Je weet dat je met seams (naden) bepaalt waar een model openknipt. Je kunt randen als seam markeren en daarna met Unwrap uitvouwen. |
| 37 | Textuur controleren | 6 | Je controleert met een raster-afbeelding of een model goed is uitgevouwen, zonder uitrekken. Daarna zet je er de echte textuur op. |

**Animatie** (H38–H44)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 38 | Tijd in frames | 6 | Je weet dat een animatie uit frames bestaat en dat de frame rate bepaalt hoeveel frames er per seconde voorbijkomen. Je kunt de lengte van een animatie en de frame rate instellen. |
| 39 | Keyframes verdiept | 7 | Je kunt niet alleen plek, maar ook draaiing en grootte animeren, keyframes in de Timeline verschuiven en keyframes weghalen. |
| 40 | De Graph Editor | 6 | Je kunt een beweging lezen als een bocht (F-Curve) in de Graph Editor, en je kiest of een beweging gelijkmatig, met optrekken en afremmen, of in sprongen gaat (Interpolation). |
| 41 | De stuiterbal | 7 | Je past twee animatieprincipes toe op een stuiterbal. Timing: een bal valt steeds sneller en stopt niet voor hij de grond raakt. Squash and stretch: de bal wordt plat als hij de grond raakt. |
| 42 | Anticipatie | 6 | Je past het principe anticipatie toe, een kleine tegenbeweging vooraf, en laat een vorm hurken, springen en landen. |
| 43 | Boog en naloop | 6 | Je past nog twee principes toe. Arcs, bewegingen lopen in een boog. Follow-through, wat los aan iets vastzit beweegt na als het geheel stopt. |
| 44 | Rigging, de basis | 7 | Je weet wat een armature is, een skelet van bones. Je kunt bones maken, een mesh eraan koppelen met Automatic Weights, en de mesh buigen in Pose Mode. |

**Geavanceerd modelleren** (H45–H49)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 45 | Sculpting | 8 | Je kunt in Sculpt Mode boetseren alsof het klei is. Je trekt bulten, drukt deuken, strijkt glad en kiest een andere kwast. |
| 46 | Retopologie | 8 | Je weet dat een gesculpt model heel veel vlakken heeft en dat dat zwaar is. Je kunt het aantal vlakken aflezen, het model lichter maken met Decimate en Remesh, en het resultaat vastleggen met Apply. |
| 47 | Curves | 7 | Je weet dat een curve een lijn is met vloeiende bochten. Je kunt een Bezier-curve toevoegen, zijn punten verplaatsen, hem verlengen en er met Bevel een buis van maken. |
| 48 | Boolean | 7 | Je kunt met de Boolean-modifier de ene vorm uit de andere snijden, ze samenvoegen of alleen het overlappende deel houden, zonder dat de vormen echt veranderen. |
| 49 | Hard-surface | 7 | Je maakt een hard, gefabriceerd object met een Bevel-modifier en Weighted Normal, en je weet waarom die samen strakke vlakken en zachte randjes geven. |

**Procedureel** (H50–H52)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 50 | Geometry Nodes | 9 | Je weet dat je met Geometry Nodes een vorm maakt met een schema van nodes, dat je altijd kunt aanpassen. Je kunt een Geometry Nodes-modifier maken, nodes toevoegen en getallen veranderen. |
| 51 | Instances | 9 | Je kunt met Geometry Nodes punten over een oppervlak verdelen en op elk punt een kopie van een vorm zetten (een instance). Zo maak je in een paar nodes een heel bos. |
| 52 | Shader nodes verdiept | 10 | Je kunt een oppervlak reliëf geven zonder het model te veranderen, met een Bump-node en met een normal map. Je weet waarom dat veel lichter is dan echte vlakken. |

**Simulaties** (H53–H56)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 53 | Rigid Body | 8 | Je weet dat Blender in een simulatie zelf uitrekent hoe dingen bewegen. Je kunt objecten Active of Passive maken met Rigid Body, de simulatie afspelen en terug naar het begin gaan. |
| 54 | Cloth | 7 | Je kunt een vlak als stof laten vallen met Cloth, en andere objecten meedoen met Collision, zodat de stof eroverheen plooit. |
| 55 | Particles | 9 | Je kunt een object duizenden kleine deeltjes laten uitstoten met een particle system, en je stelt het aantal, de snelheid, de levensduur en de vorm in. |
| 56 | Vloeistof en rook | 8 | Je kunt in een paar klikken rook of een vloeistof maken met Quick Effects, je weet wat een domain is, en je weet dat een hogere resolutie mooier en veel trager is. |

**Afwerking** (H57–H60)

| H | Titel | Stappen | Leerdoel |
|---|---|---|---|
| 57 | Eevee en Cycles | 7 | Je weet dat Eevee snel is en het licht benadert, en dat Cycles trager is en het licht echt uitrekent. Je kunt kiezen, het aantal samples instellen en de verschillen zien. |
| 58 | Compositing | 7 | Je kunt een render achteraf bewerken in de Compositor. Je geeft licht een gloed met Glare en past het contrast aan, zonder opnieuw te hoeven modelleren. |
| 59 | Video Editor | 8 | Je kunt in de Video Editor clips achter elkaar zetten, knippen en weghalen, en het resultaat als video bewaren. |
| 60 | Exporteren | 5 | Je kunt een model bewaren als glTF, FBX of OBJ, zodat je het kunt gebruiken in een game-engine, op het web of bij het 3D-printen. Je maakt een eigen eindwerk. |
