# Axionomy: werkafspraken

Portable leerpakket waarmee eerstejaars mediavormgeving (mbo) de echte Blender 5.2.3 LTS leren, in een interface die per stap groeit. Lessen zijn data (`lessen/<id>/les.yaml`, `teksten.nl.yaml`, `teksten.en.yaml`), de motor staat in `leerpad/`. Opdrachtgever en beslisser is Kevin, hoofd van de vakgroep 3D.

Nieuwe machine: draai `Zet-Op.bat`, zie [docs/10-verder-bouwen.md](docs/10-verder-bouwen.md). Keuzes en waarom: [DECISIONS.md](DECISIONS.md). Architectuur: [PLAN.md](PLAN.md).

## Communicatie

- Kevin schrijft Nederlands; antwoord in het Nederlands. Blender-termen blijven Engels.
- Label elke bewering in een rapport: [Zeker], [Waarschijnlijk] of [Giswerk]. Presenteer een aanname nooit als feit.
- Stel gerichte vragen in plaats van te gokken. Maak geen aannames over wat studenten "wel zullen snappen".

## Wat Kevin zelf beslist

- De stem (engine, of zelf inspreken), de Blender-versie en elke eigen Blender-build of C++-wijziging. Kom met een onderbouwd advies en wacht op zijn keuze.
- Het AI-model: imajev 2B is een voorlopige keuze (D-71), te vervangen in `ai/ai.json`.
- Hoe de didactiek uitpakt: hij speelt het zelf en beoordeelt het.
- Downloads vragen zijn akkoord, tenzij hij er zelf om vroeg.
- Release 1.0.0, de eerste echte release: alleen met zijn akkoord (D-77). Maak die zip, tag of release nooit op eigen initiatief.

## Harde grenzen

- Geen live internet of AI nodig in het eindproduct. Het AI-pakket is optioneel en lokaal; elk hoofdstuk werkt zonder.
- De AI-feedback is alleen formatief: geen cijfer, geen invloed op de voortgang, niets op de voortgangskaart, geen profiel. Docenten beoordelen elders. Een model schrijft niets aan de student; tips zijn teksten van een mens.
- Geen adminrechten, geen registry, niets buiten de pakketmap en de gebruikersmap (`%APPDATA%\Axionomy`, plus `Afbeeldingen\Axionomy`).
- Verdieping is een proef in H17, H26 en H41 (D-74): niet uitrollen voordat Kevin de proef heeft bekeken. De inhoud is nog niet door een docent gelezen.

## Git en GitHub

- De repo `mediavormgever-3D/Axionomy` is **privé**. Controleer dat voor elke push: `curl -s -o /dev/null -w "%{http_code}" https://api.github.com/repos/mediavormgever-3D/Axionomy` moet 404 geven. In een cloudsessie van Claude logt de proxy zelf in en geeft dezelfde opdracht 200; kijk daar of `curl -s https://api.github.com/repos/mediavormgever-3D/Axionomy` de regel `"private": true` bevat.
- Is de repo ooit openbaar, stop dan en overleg met Kevin. In de geschiedenis staan proeven van een gekloonde stem (`docs/stemtest/audio/chatterbox/demo-nl-referentie`).
- Commit klein en vaak, en houd `CHANGELOG.md` en `DECISIONS.md` bij.
- Vraagt een push om in te loggen en lukt dat niet in jouw shell, draai hem dan in het Terminal-paneel van Kevin; daar kan Git Credential Manager de browser openen.
- Werken er meer sessies tegelijk in dezelfde map, commit dan met paden erbij (`git commit -- <paden>`). Anders neem je het halve werk van de ander mee.
- `app/`, `ai/`, `dist/`, `build/` en `testresultaten/` staan niet in git. Grote bestanden horen in `tools/opzet/bestanden.json` met hun SHA-256, niet in de repo.

## Versies (D-77)

- Het nummer staat alleen in `leerpad/__init__.py` (`VERSIE`). Elke nieuwe versie krijgt een kop in `CHANGELOG.md`.
- Een nieuw nummer hoort bij een afgerond stuk werk dat naar GitHub gaat, niet bij elke commit.
- Kleine update: het laatste cijfer +1 (0.1.0 → 0.1.1). Grotere update: het middelste cijfer +1 en het laatste weer 0 (0.1.4 → 0.2.0), tot en met 0.99.
- 1.0.0 alleen met akkoord van Kevin, zie hierboven.

## Testen

Blender levert ook de Python: `app\blender\5.2\python\bin\python.exe`. Er is geen losse Python nodig.

```bash
app/blender/5.2/python/bin/python.exe -I -X utf8 tools/valideer_lessen.py
app/blender/blender.exe -b --factory-startup --python-exit-code 1 --python leerpad/tests/run.py
```

- Scenariotest in een echt Blender-venster: `.\leerpad\tests\draai_gui.ps1 -Script gui_creatief.py -Voortgang leerpad\tests\voortgang_na_h05.json`. Echte muis en toetsenbord worden genegeerd.
- Alles: `.\leerpad\tests\regressie.ps1` (lang). Elk nieuw blok krijgt een scenariotest en een regel in dat script.
- Meld een wijziging in de motor pas als klaar na een test in de echte Blender. Bekijk bij iets zichtbaars ook de schermafdruk.
- `draai_gui.ps1` zet `LEERPAD_GEEN_CREATIEF=1`, behalve voor `gui_creatief*`.
- Testversie met de knop Feedback: `tools\zip\Maak-Testzip.bat` (D-78). Krijg je feedback-zips van testers, lees ze dan met `tools/testfeedback/lees_feedback.py <zips> --png <map>` en bekijk de schermafdrukken.

## Lessen en teksten

- Eén nieuw element per stap. Volgorde per stap: eerst waarom, dan hoe (D-16). Elke zin is één ondertitel en één audiofragment.
- Elke tekst staat in het Nederlands en het Engels, met dezelfde sleutels.
- Een tip gebruikt alleen wat de student in dat hoofdstuk al kent.
- Creatieve opdrachten: bron in `tools/feedback/creatief_bron.yaml`, daarna `tools/feedback/schrijf_creatief.py`, zie [docs/06](docs/06-creatieve-opdracht.md).
- `motor.py` leest tijdens een operator in Edit Mode de mesh niet (D-62). Zie DECISIONS voor meer van zulke valkuilen; lees die voordat je de motor verandert.
