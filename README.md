# Blenama4D

Een leeromgeving waarin eerstejaars studenten mediavormgeving de **echte Blender** leren, in een interface die met elk hoofdstuk groeit. Bij de start zien ze alleen een lege 3D-ruimte; stap voor stap komt er precies één nieuw stuk interface of één nieuw concept bij. De uitleg is Nederlands of Engels (te kiezen in het menu rechts in de leerpadbalk), met tekst en stem. De Blender-interface blijft Engels. Het pakket draait volledig offline op de laptop van de student.

Dit is geen officieel product van de Blender Foundation. Het leerpakket gebruikt een ongewijzigde, officiële Blender 5.2.3 LTS.

## Status

**Bouwfase 1 klaar:** de lesmotor met H01 *De ruimte* en H02 *De kubus*, automatisch getest. Nog zonder gesproken uitleg (de stemkeuze volgt).

| Document | Inhoud |
|---|---|
| [PLAN.md](PLAN.md) | architectuur, bouwfasen, curriculum, risico's |
| [DECISIONS.md](DECISIONS.md) | alle ontwerpkeuzes met reden |
| [docs/03-bouwfase-1.md](docs/03-bouwfase-1.md) | wat er nu is, testresultaten en een speel-checklist |
| [docs/00-bronanalyse.md](docs/00-bronanalyse.md) | wat er technisch kan in Blender 5.2 |
| [docs/01-poc-onthulling.md](docs/01-poc-onthulling.md) | proof of concept uit Bouwfase 0 |
| [docs/02-stemtest.md](docs/02-stemtest.md) | stemtest (luisterpagina in `docs/stemtest/`) |
| [CHANGELOG.md](CHANGELOG.md) | wijzigingen |

## Starten (Windows)

1. Zet de officiële portable [Blender 5.2.3](https://download.blender.org/release/Blender5.2/) (Windows x64, zip) uitgepakt in `app/blender/`, zodat `app/blender/blender.exe` bestaat.
2. Dubbelklik op `Start.bat`.

Er is geen installatie en er zijn geen adminrechten nodig; alleen `%APPDATA%\Blenama4D\` wordt beschreven. Voortgangskaarten komen in `Afbeeldingen\Blenama4D`.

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
