# CHANGELOG

Opbouw volgens [Keep a Changelog](https://keepachangelog.com/nl/1.1.0/). Versies volgen de bouwfasen.

## [Onuitgebracht]

### Gewijzigd
- Naam: **Blenama4D** (app-template, gebruikersmap, zip); het Python-pakket blijft `leerpad` (D-24).
- Muis met scrollwiel verplicht; invoerkeuze muis/touchpad vervalt (D-23). Knop-contextmenu geaccepteerd (D-26).

### Toegevoegd
- Portable zip van de PoC: `tools/zip/maak_zip.py` maakt `dist/Blenama4D-PoC-0.3.zip` (413 MB, Blender 5.2.3 + PoC, zonder tests en caches) met `Start-Blenama4D.bat` en `LEESMIJ.txt`. Het startbestand waarschuwt als de zip niet is uitgepakt of te diep staat (Blender leest geen paden boven 260 tekens). `draai_poc_test.ps1 -Pakket <map>` test een uitgepakte zip: 56/56. `tools\zip\Maak-Zip.bat` maakt de zip met de Python van Blender zelf, zonder eigen Python-installatie.
- Bouwfase 0, stap 0.4: lokale stemtest. Piper (5 CC0-stemmen), Chatterbox Multilingual (2 varianten) en Parkiet; luisterpagina `docs/stemtest/index.html` met blind luisteren en beoordelingsformulier; verslag `docs/02-stemtest.md`. XTTS-v2 bewust overgeslagen (licentie vraagt expliciet akkoord).
- README.md en .gitattributes; remote `mediavormgever-3D/Blenama4D` op GitHub.
- Bouwfase 0, stap 0.3: proof of concept in `poc/` (`Start-PoC.bat`, app-template `LeerpadPoC`) en `docs/01-poc-onthulling.md`. Lege viewport, één stap ontgrendelen en weer vergrendelen; automatische GUI-test met gesimuleerde invoer (56/56), pixelvergelijking met een positieve controle, checklist voor Kevin.
- `DECISIONS.md`: D-26 (knop-contextmenu als restrisico), D-27 (F3 dicht); aanvullingen op D-04 (`TEMP`/`TMP` omleiden) en D-06 (bron-keymaps aanpassen).
- Blender 5.2.3 staat nu in `app/blender/` (niet in git).
- Bouwfase 0: `docs/00-bronanalyse.md`. De bron is Blender 5.2.0 LTS (volledige release-bronboom, geen build, geen bibliotheken) en de Python-mogelijkheden voor interface-onthulling zijn in kaart gebracht.
- Bouwfase 0: `PLAN.md` (architectuur, bouwfasen, curriculumvoorstel, risico's, open vragen) en `DECISIONS.md` (D-01 t/m D-18).
- Bronanalyse §3b: headless API-controle op de portable Blender 5.2.3 LTS die in de projectmap verscheen.
- `.gitignore`: `source files/`, `app/`, de Blender-binary en gegenereerde bestanden blijven buiten git.
