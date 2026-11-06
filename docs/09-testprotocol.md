# Testprotocol voor studentlaptops

*Doel: weten of het pakket op een echte studentlaptop werkt, voordat het de klas in gaat. Duur: ongeveer een uur, plus de wachttijd van de zware hoofdstukken.*

De automatische tests draaien op één pc, met gesimuleerde muis en toetsenbord. Wat ze niet kunnen zien, staat hieronder: een schone laptop, een account zonder adminrechten, de Windows-waarschuwing, echte klikken in bestandsvensters, en hoe traag het is.

Zekerheidslabels: **[Zeker]** = gemeten of getest. **[Waarschijnlijk]** = afgeleid. **[Giswerk]** = niet getest.

## 1. Voorbereiding

- Een laptop die lijkt op die van een student, liefst de zwakste die je verwacht.
- Een **Windows-account zonder adminrechten**, dat nog nooit Axionomy heeft gestart.
- Een muis met scrollwiel.
- **Download de zip via de browser**, zoals een student dat doet. Alleen dan geeft Windows de waarschuwing die een student ook krijgt. Een zip van een USB-stick test dat niet.

Noteer: laptopmodel, processor, videokaart, geheugen, schermresolutie, Windows-versie.

## 2. Installeren

| # | Handeling | Verwacht | OK? |
|---|---|---|---|
| 1 | Dubbelklik op de zip en start `Start.bat` vanuit dat venster | Melding dat de zip eerst moet worden uitgepakt | |
| 2 | Rechtsklik, Alles uitpakken, naar het Bureaublad | Geen foutmeldingen, ongeveer 1 GB | |
| 3 | Dubbelklik op `Start.bat` | Blauwe Windows-waarschuwing, Meer informatie, Toch uitvoeren | |
| 4 | Wacht | Blender start binnen een halve minuut, zonder vraag om adminrechten | |
| 5 | Naamvraag | Vraag om naam en taal; melding over de muis | |

## 3. Blijft het binnen de eigen map?

| # | Controle | Verwacht | OK? |
|---|---|---|---|
| 6 | `%APPDATA%\Axionomy` | Bestaat, met `voortgang.json` | |
| 7 | `%APPDATA%\Blender Foundation` | Niet aangemaakt of veranderd door Axionomy | |
| 8 | Een eigen Blender (als die er is) | Start nog met eigen instellingen en add-ons | |
| 9 | De uitgepakte map | Na afloop niets bijgeschreven buiten `__pycache__` | |

## 4. Een rondje door het pakket

Speel elk hoofdstuk hieronder helemaal uit, ook de eindopdracht. Spring met de knop Hoofdstukken. Let vooral op de punten die de automatische test niet kan: die zijn vet.

| # | Hoofdstuk | Let op | OK? |
|---|---|---|---|
| 10 | H01–H02 | Rondkijken met de middelste muisknop en het wiel voelt goed; de eerste stappen zijn begrijpelijk zonder hulp | |
| 11 | H10 | Dubbelklikken op een naam in de Outliner en typen | |
| 12 | H17 | Extruderen met echte muisbewegingen | |
| 13 | H27 | **Image, Save As: de map vinden en bewaren met een echte dubbelklik** | |
| 14 | H28 | Video met Ctrl+F12 staat in Afbeeldingen\Axionomy en speelt af | |
| 15 | H31 | Nodes verbinden door te slepen; loslaten in lege ruimte opent een zoeklijst (bekend, D-52) | |
| 16 | H32 | **Open in een Image Texture begint in de map Textures** | |
| 17 | H36 | Alt-klik op een ring, U, Mark Seam, Unwrap | |
| 18 | H41 | Graph Editor: het juiste punt aanklikken, V, Vector | |
| 19 | H44 | Ctrl+P, With Automatic Weights, de knop Pose Mode | |
| 20 | H45 | **De kwast voelt goed; Shift+spatie opent de lijst; een kwast kiezen met de muis werkt** | |
| 21 | H47 | Een curve-punt aanklikken in plaats van een handvat | |
| 22 | H48 | Het vak Object in de modifier: Cutter kiezen | |
| 23 | H50 | Een node op een lijn neerzetten | |
| 24 | H53 | Rigid Body-knop, Passive; de kubus landt op de vloer | |
| 25 | H56 | Rechtsklik, Quick Smoke, afspelen: rook is te zien | |
| 26 | H57 | Render Engine op Cycles; Max Samples vinden; **de tijd opnemen** | |
| 27 | H58 | Glare op de lijn; de render heeft een gloed | |
| 28 | H59 | **Shift+A, Movie: het venster begint in de map Textures, dubbelklik, de clip hangt aan de muis, klik** | |
| 29 | H59 | Knippen met K; Ctrl+F12; de video bevat de montage | |
| 30 | H60 | **Export, glTF: het venster staat al in de goede map, de knop bewaart het bestand** | |
| 31 | H60 | Het eindwerk, en daarna de melding dat alles klaar is | |

## 5. Rondom de lessen

| # | Handeling | Verwacht | OK? |
|---|---|---|---|
| 32 | Wereldbol, English, midden in een hoofdstuk | Tekst en knoppen Engels; bij H36 begint het hoofdstuk opnieuw (D-63) | |
| 33 | Blender sluiten en opnieuw starten | Dezelfde stap, dezelfde taal | |
| 34 | Voortgangskaart | Afbeelding met naam, hoofdstuk en stappen; de map gaat open | |
| 35 | De kaart in Canvas slepen | Lukt zonder omweg | |
| 36 | Vrij spelen en terug | Komt terug bij dezelfde stap | |
| 37 | Creatieve opdracht: Geef me een tip | Tip verschijnt, ook zonder AI-pakket | |
| 38 | Nieuwe versie uitpakken naast de oude | Voortgang blijft | |
| 39 | Map weggooien, Axionomy opnieuw uitpakken | Werkt; voortgang blijft | |

## 6. Hoe zwaar is het?

Dit is nog niet gemeten op studentlaptops [Giswerk]. Noteer de tijd, en of de laptop bruikbaar blijft:

| Meting | Tijd |
|---|---|
| Start tot eerste beeld | |
| H27: F12 met Eevee | |
| H28: video met Ctrl+F12 | |
| H45: sculpten, loopt de kwast mee met de muis? | |
| H54: doek afspelen tot frame 40 | |
| H56: rook afspelen tot frame 20 | |
| H56: water afspelen tot frame 15 | |
| H57: F12 met Cycles op 64 samples (de limiet is een minuut per beeld) | |

Duurt rook of water langer dan een paar minuten, of loopt de laptop vast? Noteer dat: dan moet de resolutie omlaag, of moet H56 op deze laptops een kijk-hoofdstuk worden. Dat is een keuze voor de vakgroep.

## 7. Uitkomst

**Met de testversie** (`Axionomy-<versie>-test.zip`, gemaakt met `tools\zip\Maak-Testzip.bat`) gaat dit vanzelf: rechtsboven staat de knop **Feedback**. Kies *Opmerking maken* op het moment dat je iets ziet; hoofdstuk, stap, de scene en een schermafdruk gaan mee. Aan het eind: *Feedback, Feedback versturen*. De zip in `Afbeeldingen\Axionomy\Feedback` mail je naar Kevin (D-78).

Zonder de testversie:

- Elk punt dat niet OK is: hoofdstuk, stap, wat er gebeurde, en liefst een schermafdruk.
- Vastgelopen zonder dat Reset stap hielp? Bewaar `%APPDATA%\Axionomy`, ook de map `tmp`.
- Getest door, op, met welke versie.

## 8. De automatische tests

Vanuit de repository, met de portable Blender in `app\blender`:

```bash
app/blender/blender.exe -b --factory-startup --python-exit-code 1 --python leerpad/tests/run.py
```

```bash
app/blender/blender.exe -b --factory-startup --python-exit-code 1 --python tools/valideer_lessen.py
```

De volledige regressie vanuit een zip, in PowerShell. Er opent steeds een Blender-venster; echte muis en toetsenbord worden genegeerd. Reken op een half uur tot een uur:

```powershell
.\leerpad\tests\regressie.ps1 -Zip dist\Axionomy-0.1.0.zip
```

De uitkomsten per test staan in `testresultaten\<test>\`, met `rapport.json` en schermafdrukken.
