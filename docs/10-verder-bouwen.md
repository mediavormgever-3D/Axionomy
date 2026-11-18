# Verder bouwen op een andere machine

Alles wat nodig is om verder te bouwen staat op GitHub. Blender en het model zijn te groot voor git; die haalt `Zet-Op.bat` op en controleert ze met SHA-256.

## Opzetten

Je hebt Windows 10 of 11 nodig, ongeveer 5 GB vrije schijfruimte en een account met toegang tot de privé-repo. Adminrechten zijn niet nodig voor Axionomy zelf; alleen voor een gewone installatie van Git.

1. Installeer [Git for Windows](https://git-scm.com/download/win). Geen adminrechten? Gebruik de portable versie.
2. Haal de repo op, in een kort pad. Windows vraagt de eerste keer om in te loggen bij GitHub.

   ```bash
   git clone https://github.com/mediavormgever-3D/Axionomy.git C:\Dev\Axionomy
   ```

3. Dubbelklik op `Zet-Op.bat`. Dit duurt een paar minuten en eindigt met een test.
4. Stel eenmalig je naam in voor je commits:

   ```bash
   git config --global user.name "Kevin Mulder"
   ```

5. Werk je met Claude Code? Open de map en begin. `CLAUDE.md` staat in de repo, dus de werkafspraken komen vanzelf mee.

Wil je het model niet: `Zet-Op.bat -ZonderAI`. Axionomy werkt dan gewoon, en de student krijgt vragen om zelf te kijken.

`Zet-Op.bat` gebruikt de volledige paden naar PowerShell, curl, tar en cmd in `C:\Windows\System32`. Het werkt dus ook als die map niet in PATH staat. Alleen Git moet in PATH staan; de installatie van Git for Windows regelt dat.

## Wisselen tussen machines

Begin met `git pull` en eindig met `git push`. Werk je op twee machines tegelijk, dan kan het botsen; dat is op te lossen, maar het kost tijd. Grote bestanden veranderen niet tussen machines, tenzij `tools/opzet/bestanden.json` verandert. Draai dan `Zet-Op.bat` opnieuw.

## Wat waar staat

| Wat | Waar | Op een nieuwe machine |
|---|---|---|
| Motor, lessen, teksten, tests, gereedschap, documentatie | git | met `git clone` |
| Werkafspraken voor Claude | `CLAUDE.md` in git | met `git clone` |
| Blender 5.2.3 (`app/blender`) | blender.org, plus een eigen kopie op GitHub | met `Zet-Op.bat` |
| AI-pakket (`ai/`): llama.cpp en imajev 2B | hun eigen bron, plus een eigen kopie op GitHub | met `Zet-Op.bat` |
| Zips voor studenten (`dist/`) | [GitHub Releases](https://github.com/mediavormgever-3D/Axionomy/releases) | opnieuw te maken met `tools\zip\Maak-Zip.bat` |

De eigen kopie staat in de privé-release `dev-bestanden`. `Zet-Op.bat` gebruikt die alleen als de oorspronkelijke bron niet meer werkt. Een nieuw groot bestand zet je met zijn SHA-256 in `tools/opzet/bestanden.json` en daarna op GitHub met `tools\opzet\publiceer_bestanden.ps1`.

## Wat niet meekomt

- **Ingesproken stem.** Opnames komen in `tools/inspreken/opnames` en de verwerkte audio in `lessen/<id>/audio`. De verwerkte audio hoort in git te komen zodra Kevin inspreekt; voor de ruwe opnames is nog niets besloten. Op 5 november 2026 zijn er nog geen opnames.
- **Meetresultaten** (`testresultaten/`, 9 GB): testrenders, trainsets en de modellen voor de metingen. De uitkomsten staan in DECISIONS.md en in het rapport. Opnieuw maken kan met de scripts in `tools/feedback`; Gemma en imajev 4B moet je dan zelf ophalen.
- **Stemproeven** (`tools/stem/modellen`, `tools/stem/.venv-*`): alleen nodig om de TTS-vergelijking uit `docs/02-stemtest.md` over te doen.
- **Blender-broncode** (`source files/`): alleen naslag voor `docs/00-bronanalyse.md`. Te downloaden bij Blender zelf.
- **Claude-geheugen en gesprekken**: die blijven op de oude machine. Wat ertoe doet, staat in `CLAUDE.md` en `DECISIONS.md`.
- **Voortgang van een student** (`%APPDATA%\Axionomy`): hoort bij de gebruiker, niet bij het project.

## Open bij Kevin

Stand op 5 november 2026; kijk ook in DECISIONS.md.

- Engelse stem kiezen, en de Nederlandse tekst inspreken.
- Of studenten de knop Hoofdstukken houden (D-61).
- Modelkeuze bevestigen (D-71), een echte studentenlaptop meten met `ai\Meet-snelheid.bat`, en een test met echt studentenwerk.
- Advies van de privacyfunctionaris over de AI-feedback.
- Verdieping: de proef bekijken, de inhoud laten nakijken, en bepalen of het in een versie komt (D-74).
- Licentie van het pakket (D-13).
- Wat er gebeurt met de tag en de release `v1.0.0` uit de oude nummering (D-77).
