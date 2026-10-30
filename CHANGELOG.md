# CHANGELOG

Opbouw volgens [Keep a Changelog](https://keepachangelog.com/nl/1.1.0/). Versies volgen de bouwfasen.

## [Onuitgebracht]

### Toegevoegd
- Bouwfase 0, stap 0.3: proof of concept in `poc/` (`Start-PoC.bat`, app-template `LeerpadPoC`) en `docs/01-poc-onthulling.md`. Lege viewport, één stap ontgrendelen en weer vergrendelen; automatische GUI-test met gesimuleerde invoer (56/56), pixelvergelijking met een positieve controle, checklist voor Kevin.
- `DECISIONS.md`: D-26 (knop-contextmenu als restrisico), D-27 (F3 dicht); aanvullingen op D-04 (`TEMP`/`TMP` omleiden) en D-06 (bron-keymaps aanpassen).
- Blender 5.2.3 staat nu in `app/blender/` (niet in git).
- Bouwfase 0: `docs/00-bronanalyse.md`. De bron is Blender 5.2.0 LTS (volledige release-bronboom, geen build, geen bibliotheken) en de Python-mogelijkheden voor interface-onthulling zijn in kaart gebracht.
- Bouwfase 0: `PLAN.md` (architectuur, bouwfasen, curriculumvoorstel, risico's, open vragen) en `DECISIONS.md` (D-01 t/m D-18).
- Bronanalyse §3b: headless API-controle op de portable Blender 5.2.3 LTS die in de projectmap verscheen.
- `.gitignore`: `source files/`, `app/`, de Blender-binary en gegenereerde bestanden blijven buiten git.
