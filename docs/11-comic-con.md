# Comic Con-editie

Een uitgeklede Axionomy voor de stand op Heroes Dutch Comic Con (21 en 22 november 2026). Een bezoeker typt zijn naam en kiest daarna uit vijf korte, begeleide scènes in de echte Blender 5.2.3. Elke scène eindigt met een render: een plaatje en een filmpje.

Het is een aparte app-template (`AxionomyComicCon`) naast Axionomy, met dezelfde Blender uit `app/blender`. De lesmotor (`leerpad/`) is niet veranderd (D-79). Welke scènes erin zitten en waarom: D-84.

## Starten

1. Eenmalig: `Zet-Op.bat`, zodat `app\blender` er staat (zoals voor Axionomy).
2. Dubbelklik op **`Start-ComicCon.bat`**. Blender opent op volledig scherm met het venster *Welkom! Hoe heet je?*
3. De bezoeker typt zijn naam en klikt op **Start!**. Met het toetsenbord is het twee keer Enter: de eerste Enter sluit het tekstveld af, de tweede start (gemeten).
4. Klaar met een bezoeker: klik rechtsboven op **Volgende bezoeker**. Alles van die bezoeker gaat weg, behalve de renders.

Rechtsboven zit het menu ☰ *Voor de docent*: de map met renders openen, volledig scherm aan of uit, en afsluiten. Ctrl+Q sluit ook af.

## De vijf scènes

Bovenin staan de knoppen **1 Opblazen**, **2 Slopen**, **3 Desintegreren**, **4 Groeien** en **5 Vuur**. De bezoeker mag kiezen en in elke volgorde. Een scène wordt pas gebouwd als iemand erheen gaat (± 1 seconde). Een kaart onderin het beeld geeft de stap, met een regel *In echte Blender: …* eronder. De knop of het veld van de stap licht rood op, en de juiste Properties-tab gaat vanzelf open. Een stap gaat pas door als de bezoeker het echt heeft gedaan. Wie vastloopt, klikt op **Sla over**.

| Scène | Wat de bezoeker doet | Wat er echt in Blender gebeurt |
|---|---|---|
| **1 Opblazen** (Cloth) | Afspelen; Pressure; Gravity, Vertex Mass, Tension of Air Viscosity; een materiaal (Ballon, Chroom, Goud, Snoep, Gelei, Glitter) | De naam is een gesloten mesh met Cloth en Pressure (keyframes). Op het hoogtepunt spuit een particle system confetti weg. |
| **2 Slopen** (Rigid Body) | Afspelen; een wapen (Sloopkogel, Kanonskogel, Meteoriet, Bowlingbal); Snelheid, Scale, een Explosie, Bounciness en Friction; een planeet (Maan tot Jupiter, of de ruimte); een materiaal (Speelgoed, Baksteen, IJs, Goud, Glas) | De naam in hoofdletters, uit ± 500 blokken, elk een Rigid Body (Start Deactivated). De kogel is Animated en volgt keyframes. De explosie is een Force Field. Gravity staat in de Scene-tab; bij de klap gaat de Speed van de Rigid Body World omlaag (slow motion) en op het eind weer omhoog. De camera schudt (Noise-modifier op de F-Curves). |
| **3 Desintegreren** (particles) | Afspelen; een Force Field (Wind, Vortex, Turbulence, Zwart gat) en Strength; Number (hoe grof) en de richting (van links, rechts, boven of onder); een materiaal en de kleur van de gloed | Een particle system op de naam met de Explode-modifier: elke particle neemt een stukje mee. Een Blend-texture met Influence ▸ Time bepaalt wanneer welk stukje loslaat. Een tweede particle system maakt gloeiend stof. In het materiaal loopt een gloeiende rand mee. |
| **4 Groeien** (Geometry Nodes) | Afspelen; waar de naam uit groeit (Blokjes, Munten, Kristallen, Bloemen, Donuts); Density, Scale, Random Rotation, Random Scale, Seed; Wave | Een Geometry Nodes-modifier: Distribute Points on Faces ▸ Instance on Points, met Random Value en Rotate Rotation. Groei en golf hangen aan Scene Time, zonder keyframes. De camera draait langzaam om de naam. |
| **5 Vuur** (Mantaflow) | Afspelen; de kleur van het vuur (Kampvuur, Blauw, Groen, Paars); Fuel en Vorticity; wind | De naam is een Fluid Flow (Fire), een kubus eromheen het Domain (Gas). Het vuur is een Principled Volume (Blackbody, of Emission voor gekleurd vuur). Wind is een Force Field. De letters zijn houtskool met gloeiende sintels. |

Na **Render** gebeurt dit vanzelf: de physics wordt uitgerekend, Blender rendert het plaatje van het hoogtepunt (render-venster), daarna het filmpje, en dat speelt in Blenders eigen speler. Esc sluit de speler. Tijdens het renderen staat de viewport op Solid.

**Let op bij Slopen en Vuur:** de eerste keer afspelen rekent Blender de simulatie uit. Dat gaat langzamer dan echte tijd; de tweede keer is het vloeiend. De kaart zegt dat ook tegen de bezoeker.

## Waar de renders staan

`Afbeeldingen\Axionomy\Comic Con`, bijvoorbeeld `2026-11-21 14.03.05 Daniël - Slopen.png` en `… - Slopen-0001-0120.mp4`. Blender zet de frames zelf achter de naam van een filmpje.

**Let op:** in de bestandsnamen staan de voornamen van bezoekers, en veel bezoekers zijn minderjarig. Spreek vooraf af wat je met de renders doet (meegeven, mailen, of na de beurs wissen) [Waarschijnlijk is dit een AVG-punt; dat beoordeelt de privacyfunctionaris].

De cache van het vuur staat in `%APPDATA%\Axionomy\ComicCon\tmp\comiccon_vuur_*` (± 50–100 MB per bezoeker); bij elke nieuwe bezoeker in Vuur gaat de oude weg.

## Tijden en de standcomputer

Gemeten op 19 november op een laptop met een i9-13980HX en een RTX 4090 (Blender rendert op de 4090), met volle render (1280×720, 24 samples):

| Scène | Physics uitrekenen | Plaatje | Filmpje | Wachten na Render |
|---|---|---|---|---|
| Opblazen (96 frames) | 7,7 s | 1,2 s | 22,8 s | 32 s |
| Slopen (120 frames) | 2,8 s* | 1,1 s | 42,2 s | 46 s |
| Desintegreren (120 frames) | 4,8 s | 1,2 s | 59,0 s | 65 s |
| Groeien (120 frames) | 0,2 s | 1,2 s | 59,7 s | 61 s |
| Vuur (96 frames) | 47,3 s | 1,3 s | 52,6 s | 101 s |

\* Slopen was al helemaal afgespeeld; anders kost het uitrekenen ± 10 s. Alle zes tests geslaagd [Zeker].

De stand krijgt een workstation met een RTX 5090. Het renderen gaat daar waarschijnlijk sneller [Waarschijnlijk]. Rigid Body (Slopen) en Mantaflow (Vuur) rekenen op de processor; Bullet gebruikt één kern, dus daar scheelt een snellere videokaart niets [Zeker voor Bullet; voor Mantaflow telt het aantal kernen].

Meet het vóór de beurs op de standcomputer: dubbelklik `comiccon\tests\Meet-Tijden.bat` (alle vijf scènes, ± 10 minuten), of draai één scène:

```powershell
.\comiccon\tests\draai_gui.ps1 -Script gui_slopen.py -VolleRender
```

De uitvoer toont regels als `TIJD Slopen: filmpje 41.0 s`. Duurt het te lang, zet dan in `comiccon/instellingen.py`:
- `RENDER_PROCENT = 50` (640×360, ongeveer 3× sneller), of
- `SAMPLES = 12` (minder ruis-onderdrukking, ongeveer 2× sneller), of
- `VUUR_RESOLUTIE = 64` (grover vuur, sneller uitgerekend). Op een snelle workstation mag hij juist omhoog (96 of 112) voor scherper vuur.

Speel ook zelf één ronde met de muis: of het eerste afspelen van Slopen en Vuur te doen is, en of de interface groot genoeg is op dat scherm (`UI_SCHAAL`).

## Instellingen

Alles staat in `comiccon/instellingen.py`: resolutie, samples, de resolutie van het vuur, de maximale lengte van een naam (14) en de grootte van de interface.

## Wat er dicht zit

- Sneltoetsen zijn een whitelist (zoals D-06): alleen afspelen (spatie), door de tijdlijn klikken, de viewport draaien en zoomen (middelste muisknop, wiel), F12 (onze render) en Esc. Wissen, verplaatsen, opslaan, F3, Tab, N en T doen niets (getest).
- De Properties-editor toont alleen onze panels, met Blenders namen (Pressure, Mass, Strength, Number, Density, Fuel, …). De tabs zijn de echte tabs.
- De viewport kijkt door de camera. Wie wegdraait, klikt op **Camera** in de header.

## Tests

Op Windows met `draai_gui.ps1` (hierboven), op Linux met `comiccon/tests/draai_gui.sh <script> <blender>` (Xvfb).

| Test | Wat |
|---|---|
| `gui_naam.py` | naam typen met het toetsenbord, een teken dat de fonts niet kennen, spatie speelt af, gevaarlijke toetsen doen niets |
| `gui_opblazen.py` | Opblazen helemaal, met render en Volgende bezoeker |
| `gui_slopen.py` | Slopen: vóór de klap staat de naam stil, na de klap vliegen blokken; alle wapens, planeten en materialen; render |
| `gui_desintegreren.py` | Desintegreren: alle Force Fields, richtingen en materialen, zwart gat; render |
| `gui_groeien.py` | Groeien: alle objecten, meer Density = meer objecten, Wave; render; node groups weg na Volgende bezoeker |
| `gui_vuur.py` | Vuur: cache in de tijdelijke map, alle kleuren, Fuel, Vorticity, wind; render |

Zonder `-VolleRender` renderen de tests klein en kort: dat test de logica, niet de snelheid.

## Fonts

In `comiccon/fonts`: Titan One (Opblazen, Slopen, Groeien, Vuur; OFL) en Anton (Desintegreren; OFL), van Google Fonts. Een naam mag alleen tekens bevatten uit `naam.TEKENS`: letters met accenten (ë, é, ç, ø, ł, …), cijfers en `- ' . ! &`. Andere tekens (bijvoorbeeld een emoji) laat Blender weg.

## De zip voor de standcomputer

Dubbelklik `tools\zip\Maak-ComicConZip.bat`. Dan staat er `dist\Axionomy-ComicCon-<versie>.zip` (D-89): Blender, de Comic Con-editie, de tests en een `LEESMIJ.txt` voor de stand, zonder lesmotor en lessen. Alles behalve Blender komt uit de laatste commit, dus commit eerst. Op de standcomputer: uitpakken naar een kort pad en `Start-ComicCon.bat`; `Zet-Op.bat` is daar niet nodig.

## Verder bouwen

`D:\AI\Axionomy-ComicCon` is een git-checkout van de branch `comiccon` (zelfde repo als `D:\AI\Axionomy`). De branch is nog niet samengevoegd met `main`.
