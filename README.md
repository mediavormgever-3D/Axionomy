# Axionomy — Mastering Blender from the grid up

Een leeromgeving waarin eerstejaars studenten mediavormgeving de **echte Blender** leren, in een interface die met elk hoofdstuk groeit. Bij de start zien ze alleen een lege 3D-ruimte; stap voor stap komt er precies één nieuw stuk interface of één nieuw concept bij. De uitleg is Nederlands of Engels (te kiezen in het menu rechts in de leerpadbalk), met tekst en stem. De Blender-interface blijft Engels. Het pakket draait volledig offline op de laptop van de student.

Dit is geen officieel product van de Blender Foundation. Het leerpakket gebruikt een ongewijzigde, officiële Blender 5.2.3 LTS.

## Status

**Alle 60 hoofdstukken zijn gebouwd en automatisch getest**, in het Nederlands en het Engels, met een creatieve opdracht aan het eind van elk hoofdstuk. Nog niet: gesproken uitleg, een speelronde met studenten, en macOS.

| Document | Inhoud |
|---|---|
| [docs/07-handleiding-student.md](docs/07-handleiding-student.md) | studentenhandleiding, Nederlands en Engels |
| [docs/08-handleiding-docent.md](docs/08-handleiding-docent.md) | docentenhandleiding: uitrollen, beoordelen, inspreken, een hoofdstuk toevoegen |
| [docs/09-testprotocol.md](docs/09-testprotocol.md) | testprotocol voor studentlaptops, en de automatische tests |
| [docs/06-creatieve-opdracht.md](docs/06-creatieve-opdracht.md) | de creatieve opdracht en het optionele AI-pakket |
| [docs/10-verder-bouwen.md](docs/10-verder-bouwen.md) | verder bouwen op een andere machine: wat in GitHub staat en wat niet |
| [docs/11-comic-con.md](docs/11-comic-con.md) | Comic Con-editie: drie korte scènes met je naam, voor de stand (`Start-ComicCon.bat`) |
| [PLAN.md](PLAN.md) | architectuur, bouwfasen, curriculum, risico's |
| [DECISIONS.md](DECISIONS.md) | alle ontwerpkeuzes met reden |
| [CHANGELOG.md](CHANGELOG.md) | wijzigingen |
| [docs/03](docs/03-bouwfase-1.md), [04](docs/04-bouwfase-2.md), [05](docs/05-bouwfase-3.md) | per bouwfase: testresultaten, bevindingen, speel-checklists |
| [docs/00-bronanalyse.md](docs/00-bronanalyse.md), [01](docs/01-poc-onthulling.md), [02](docs/02-stemtest.md) | bronanalyse, proof of concept, stemtest |

## Verder bouwen op een andere machine

Haal de repo op en dubbelklik op `Zet-Op.bat`. Dat haalt Blender en het AI-pakket op, controleert ze en test de motor. Zie [docs/10-verder-bouwen.md](docs/10-verder-bouwen.md). De werkafspraken staan in [CLAUDE.md](CLAUDE.md).

## Starten (Windows)

1. Draai `Zet-Op.bat`, of zet de officiële portable [Blender 5.2.3](https://download.blender.org/release/Blender5.2/) (Windows x64, zip) uitgepakt in `app/blender/`, zodat `app/blender/blender.exe` bestaat.
2. Dubbelklik op `Start.bat`.

Er is geen installatie en er zijn geen adminrechten nodig; alleen `%APPDATA%\Axionomy\` wordt beschreven. Voortgangskaarten komen in `Afbeeldingen\Axionomy`.

Een portable zip voor studenten maak je met een dubbelklik op `tools\zip\Maak-Zip.bat` (gebruikt de Python in Blender). De zip komt in `dist\` (± 410 MB).

## Inspreken

Dubbelklik op `tools\inspreken\Inspreken.bat`; de site opent in de browser (D-60). Links staan de hoofdstukken, in het midden de zin. **Spatie** neemt op, **Enter** stopt en gaat door, **P** luistert terug. Elke opname komt meteen in de juiste lesmap. Kies linksboven de taal van de zinnen: elke taal heeft eigen opnames, dus een Engelse spreker kan er los naast. Iemand anders laten inspreken: maak op de site een meeneembestand, en voeg de zip die terugkomt daar weer toe. De ruwe opnames staan in `tools/inspreken/opnames/` (niet in git): maak daar zelf een reservekopie van.

## Lessen en tests

- Lessen zijn alleen data: `lessen/<hoofdstuk>/les.yaml`, `teksten.nl.yaml`, `demo.py`; het UI-register staat in `lessen/_ui_register.yaml`.
- Controleren: `app\blender\5.2\python\bin\python.exe tools\valideer_lessen.py`
- Headless tests: `app\blender\blender.exe -b --factory-startup --python-exit-code 1 --python leerpad\tests\run.py`
- Scenariotests openen een Blender-venster; laat dat zichtbaar tijdens de test. Bedekt Windows het venster, dan zijn schermafdrukken zwart en werkt het aanwijzen van gizmo's niet.
- Scenariotest: `leerpad\tests\draai_gui.ps1 -Script gui_h01_h02.py -Voortgang leerpad\tests\voortgang_nieuw.json`
- Per blok is er een scenariotest (`gui_h01_h02.py` t/m `gui_h29_h33.py`), elk met een eigen voortgangsbestand als startpunt (bijv. `voortgang_na_h28.json` voor H29–H33).

## Licentie

Nog te bepalen (zie D-13 in `DECISIONS.md`). Voorstel: code GPL-3.0-or-later, lesinhoud met een eigen licentie. Blender zelf valt onder de GPL-3.0; zie de map `license/` in de Blender-download.
