# Blenama4D

Een leeromgeving waarin eerstejaars studenten mediavormgeving de **echte Blender** leren, in een interface die met elk hoofdstuk groeit. Bij de start zien ze alleen een lege 3D-ruimte; stap voor stap komt er precies één nieuw stuk interface of één nieuw concept bij. De uitleg is Nederlands, met tekst en stem. De Blender-interface blijft Engels. Het pakket draait volledig offline op de laptop van de student.

Dit is geen officieel product van de Blender Foundation. Het leerpakket gebruikt een ongewijzigde, officiële Blender 5.2.3 LTS.

## Status

**Bouwfase 0: onderzoek en plan.** Er is nog geen lesmotor; wel een werkende proof of concept.

| Document | Inhoud |
|---|---|
| [PLAN.md](PLAN.md) | architectuur, bouwfasen, curriculum, risico's, open vragen |
| [DECISIONS.md](DECISIONS.md) | alle ontwerpkeuzes met reden |
| [docs/00-bronanalyse.md](docs/00-bronanalyse.md) | wat er technisch kan in Blender 5.2 |
| [docs/01-poc-onthulling.md](docs/01-poc-onthulling.md) | proof of concept: lege viewport en één stap ontgrendelen |
| [CHANGELOG.md](CHANGELOG.md) | wijzigingen |

## Proof of concept proberen (Windows)

1. Zet de officiële portable [Blender 5.2.3](https://download.blender.org/release/Blender5.2/) (Windows x64, zip) uitgepakt in `app/blender/`, zodat het pad `app/blender/blender.exe` bestaat.
2. Dubbelklik op `poc/Start-PoC.bat`.

Er is geen installatie en er zijn geen adminrechten nodig; alleen `%APPDATA%\LeerpadPoC\` wordt beschreven.

Een portable zip om op een andere laptop te proberen maak je door te dubbelklikken op `tools\zip\Maak-Zip.bat`; die gebruikt de Python die in Blender zit, dus je hoeft zelf geen Python te installeren. De zip komt in `dist/Blenama4D-PoC-0.3.zip` (± 410 MB): Blender plus de PoC, met `Start-Blenama4D.bat` en `LEESMIJ.txt` bovenin. Testen op een uitgepakte zip: `poc\tests\draai_poc_test.ps1 -Pakket <map>`.

## Licentie

Nog te bepalen (zie D-13 in `DECISIONS.md`). Voorstel: code GPL-3.0-or-later, lesinhoud met een eigen licentie. Blender zelf valt onder de GPL-3.0; zie de map `license/` in de Blender-download.
