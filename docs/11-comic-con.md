# Comic Con-editie

Een uitgeklede Axionomy voor de stand op Heroes Dutch Comic Con (21 en 22 november 2026). Een bezoeker typt zijn naam en doet daarna drie korte, begeleide scènes in de echte Blender 5.2.3. Elke scène eindigt met een render.

Het is een aparte app-template (`AxionomyComicCon`) naast Axionomy, met dezelfde Blender uit `app/blender`. De lesmotor (`leerpad/`) is niet veranderd (D-79).

## Starten

1. Eenmalig: `Zet-Op.bat`, zodat `app\blender` er staat (zoals voor Axionomy).
2. Dubbelklik op **`Start-ComicCon.bat`**. Blender opent op volledig scherm met het venster *Welkom! Hoe heet je?*
3. De bezoeker typt zijn naam en klikt op **Start!**. Met het toetsenbord is het twee keer Enter: de eerste Enter sluit het tekstveld af, de tweede start (gemeten).
4. Klaar met een bezoeker: klik rechtsboven op **Volgende bezoeker**. Alles van die bezoeker gaat weg, behalve de renders.

Rechtsboven zit het menu ☰ *Voor de docent*: de map met renders openen, volledig scherm aan of uit, en afsluiten. Ctrl+Q sluit ook af.

## De drie scènes

Bovenin staan de knoppen **1 Opblazen**, **2 Comic** en **3 Film**. De bezoeker mag in elke volgorde. Een scène wordt pas gebouwd als iemand erheen gaat (± 1 seconde). Een kaart onderin het beeld geeft de stap, met een regel *In echte Blender: …* eronder. De knop of het veld van de stap licht rood op, en de juiste Properties-tab gaat vanzelf open. Een stap gaat pas door als de bezoeker het echt heeft gedaan. Wie vastloopt, klikt op **Sla over**.

| Scène | Wat de bezoeker doet | Wat er echt in Blender gebeurt | Render |
|---|---|---|---|
| **1 Opblazen** (physics) | Afspelen; Pressure hoger of onder nul; Gravity, Vertex Mass, Tension of Air Viscosity; een materiaal uit een lijstje (Ballon, Chroom, Goud, Snoep, Gelei, Glitter); renderen | De naam is een gesloten mesh met de Cloth-modifier en Pressure. Pressure loopt met keyframes op tot het hoogtepunt (frame 34). Daar spuit een particle system achter de naam confetti weg. De vloer heeft Collision. | Plaatje van het hoogtepunt + filmpje van 96 frames (4 s) |
| **2 Comic** (shading) | Stijl (Held, Schurk, Retro, Manga) en kleur; dikte van de zwarte lijn; een geluid (POW!, BAM!, KAPOW!…) en een tekstvak; afspelen; renderen | Toon shading (Diffuse ▸ Shader to RGB ▸ Color Ramp), zwarte lijn met de Solidify-modifier (inverted hull), achtergrond van alleen nodes, orthografische camera | Stripplaatje |
| **3 Film** (licht en camera) | Genre (Sci-fi, Horror, Fantasy, Actie); camerabeweging (Inzoomen, Rondje, Kraan omhoog, Schudden) en afspelen; kleur en sterkte van de Key Light; mist | Spot-lampen in een Volume Scatter-mist geven lichtbundels; een camera-rig met Track To; Depth of Field; vonken als particles; een flikkerlamp met een Noise-modifier op een F-Curve | Plaatje + trailer van 84 frames (3,5 s) |

Na **Render** gebeurt dit vanzelf: de physics wordt gebakken, Blender rendert het plaatje (render-venster), daarna het filmpje, en het filmpje speelt in Blenders eigen speler. Esc sluit de speler. Tijdens het renderen staat de viewport op Solid, zodat de render sneller gaat.

## Waar de renders staan

`Afbeeldingen\Axionomy\Comic Con`, bijvoorbeeld `2026-11-21 14.03.05 Daniël - Opblazen.png` en `… - Opblazen-0001-0096.mp4`. Blender zet de frames zelf achter de naam van een filmpje.

**Let op:** in de bestandsnamen staan de voornamen van bezoekers, en veel bezoekers zijn minderjarig. Spreek vooraf af wat je met de renders doet (meegeven, mailen, of na de beurs wissen) [Waarschijnlijk is dit een AVG-punt; dat beoordeelt de privacyfunctionaris].

## Voor de beurs: testen op de laptop van de stand

De rendertijd hangt bijna helemaal af van de laptop. Hier is alles getest op een server zonder videokaart (softwarematig tekenen, 2 processorkernen). De tijden daarvan zeggen niets over de stand.

Meet daarom vóór 20 november op de echte laptop:

```powershell
.\comiccon\tests\draai_gui.ps1 -Script gui_opblazen.py -VolleRender
.\comiccon\tests\draai_gui.ps1 -Script gui_comic_film.py -VolleRender
```

De uitvoer toont regels als `TIJD Opblazen: filmpje 41.0 s`. Duurt een filmpje langer dan een halve minuut, zet dan in `comiccon/instellingen.py`:
- `RENDER_PROCENT = 50` (640×360, ongeveer 3× sneller), of
- `SAMPLES = 12` (minder ruis-onderdrukking, ongeveer 2× sneller).

Speel ook zelf één ronde met de muis: of het afspelen van scène 1 vloeiend genoeg is (de Cloth-simulatie rekent de eerste keer live mee), en of de interface groot genoeg is op dat scherm (`UI_SCHAAL`).

## Instellingen

Alles staat in `comiccon/instellingen.py`: resolutie, samples, de tekst boven de filmtitel (`PRESENTEERT`), de maximale lengte van een naam (14) en de grootte van de interface.

## Wat er dicht zit

- Sneltoetsen zijn een whitelist (zoals D-06): alleen afspelen (spatie), door de tijdlijn klikken, de viewport draaien en zoomen (middelste muisknop, wiel), F12 (onze render) en Esc. Wissen, verplaatsen, opslaan, F3, Tab, N en T doen niets (getest).
- De Properties-editor toont alleen onze panels, met Blenders namen (Pressure, Vertex Mass, Thickness, Density, …). De tabs zijn de echte tabs.
- De viewport kijkt door de camera. Wie wegdraait, klikt op **Camera** in de header.

## Tests

Op Windows met `draai_gui.ps1` (hierboven), op Linux met `comiccon/tests/draai_gui.sh <script> <blender>` (Xvfb).

| Test | Wat |
|---|---|
| `gui_opblazen.py` | scène 1 helemaal, met render (plaatje + filmpje) en Volgende bezoeker |
| `gui_comic_film.py` | scène 2 en 3 helemaal, alle stijlen en genres, renders, terug naar een eerdere scène |
| `gui_naam.py` | naam typen met het toetsenbord, een teken dat de fonts niet kennen, spatie speelt af, gevaarlijke toetsen doen niets |

Zonder `-VolleRender` renderen de tests klein en kort: dat test de logica, niet de snelheid.

## Fonts

In `comiccon/fonts`: Titan One (scène 1, OFL), Luckiest Guy (scène 2, Apache 2.0) en Anton (scène 3, OFL), van Google Fonts. Een naam mag alleen tekens bevatten die in alle drie staan: letters met accenten (ë, é, ç, ø, ł, …), cijfers en `- ' . ! &`. Andere tekens (bijvoorbeeld een emoji) laat Blender weg.
