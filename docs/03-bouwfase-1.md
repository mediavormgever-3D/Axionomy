# 03 – Bouwfase 1: lesmotor, H01 en H02

*30-10-2026. Status: **gebouwd en automatisch getest**; jouw speelronde staat nog open (§5).*

Zekerheidslabels: **[Zeker]** = gemeten of getest. **[Waarschijnlijk]** = afgeleid. **[Giswerk]** = niet getest.

## 1. Wat er nu is

Dubbelklik `Start.bat` (of pak `dist\Blenama4D-0.1.0.zip` uit en start daar `Start.bat`). Blenama4D start de officiële Blender 5.2.3 met:

- **De lesmotor** (`leerpad/`): leest de lessen uit `lessen/`, zet per stap precies één stuk interface open, controleert of de student het echt gedaan heeft en bewaart de voortgang.
- **H01 De ruimte** (12 stappen) en **H02 De kubus** (10 stappen), met demo, hints, eindopdracht en terugblik met herhaling en verdieping (links naar de Blender Manual 5.2, gecontroleerd).
- **Leerpadbalk** bovenin: hoofdstuk, stap, *Verder* (alleen bij uitlegstappen), *Beginbeeld*, *Hint*, *Herhaal uitleg*, *Reset stap*, *Vorig hoofdstuk*, *Bekijk demo*, *Vrij spelen* (bij de terugblik) en *Voortgangskaart*.
- **Ondertitelkaart** onderin: de zinnen van de stap één voor één; de huidige zin wit, eerdere grijs; hints in blauw.
- **Aanwijzen in 3D**: pulserende stippen (oorsprong, "spot de stippen") en een doorzichtig blauw spookvak (H02).
- **Voortgangskaart** (PNG) na elk hoofdstuk en via de knop: naam, hoofdstuk, datum, een beeld van de eindopdracht, leerdoel, tijd, stappen, hints, resets en een strook met alle hoofdstukken. Komt in `Afbeeldingen\Blenama4D`; de map gaat open.
- **Eerste start**: Blenama4D vraagt de naam en meldt dat een muis met scrollwiel nodig is.
- **Zip**: `tools\zip\Maak-Zip.bat` maakt `dist\Blenama4D-<versie>.zip` met de Python van Blender zelf.

Nog **niet**: gesproken uitleg. De stemkeuze is aan jou (D-28). De pipeline staat klaar: na je keuze maakt één commando alle audio, bijvoorbeeld `tools\stem\.venv-piper\Scripts\python.exe tools\stem\maak_audio.py --engine piper --stem nl_NL-alex-medium` (H01: 40 zinnen in 16 s, getest in een proefmap). Blender leest die bestanden en de ondertitels volgen de lengte van de audio [Zeker]. Ook nog niet: detectie van echte stilstand voor hints (nu: tijd sinds het begin van de stap).

## 2. Hoe een stap werkt

Een stap is klaar als (D-29): het predicaat waar is, er geen sleepbeweging of G-verplaatsing meer loopt, de stap minstens 1,5 s loopt, en het niet al vanzelf goed stond bij het begin. Daarna verschijnt "Goed zo!" en volgt de volgende stap. Voltooide stappen blijven voltooid, ook na Ctrl+Z.

Lessen zijn alleen data. Een stap in `les.yaml`:

```yaml
- id: rode-pijl
  tekst: rode_pijl                 # zinnen in teksten.nl.yaml: eerst waarom, dan hoe
  nieuw: gizmo.verplaats           # precies één nieuw element (de validator dwingt dit af)
  klaar_als:
    alle:
      - {verplaatst: {object: Cube, as: X, minimaal: 1.0}}
      - {niet_verplaatst: {object: Cube, assen: [Y, Z]}}
  hint: {na_seconden: 25, tekst: rode_pijl_hint}
```

Controleren zonder Blender te starten: `app\blender\5.2\python\bin\python.exe tools\valideer_lessen.py`.

## 3. Testresultaten

| Test | Wat | Uitkomst |
|---|---|---|
| Validator | alle lessen + register; didactische regels (D-16, D-22) | in orde [Zeker] |
| Headless (`leerpad/tests/run.py`) | validator met opzettelijk kapotte lessen, voortgang (opslaan, kapot bestand, back-up), predicaten, UI-register, whitelist | **20/20** [Zeker] |
| Scenario (`leerpad/tests/gui_h01_h02.py`) | H01 en H02 van begin tot eind in een echte Blender, met gesimuleerde muis en toetsen | **84/84** vanuit de projectmap, **85/85** vanuit de uitgepakte zip [Zeker] |
| `Start.bat` uit de uitgepakte zip | start de juiste Blender met de app-template | werkt [Zeker] |

Wat de scenariotest onder andere bewijst:
- Na **elke** stap zijn de actieve sneltoetsen precies de whitelist: niets meer, niets minder (17 keer gecontroleerd).
- 35 sluiproutes (F3, spatie, Shift+A, Tab, N, T, Ctrl+Z, Ctrl+Q, Delete, G, rechtsklik, slepen met links, ...) doen niets in stap 2, gemeten aan toestand én pixels, met een positieve controle.
- Draaien, zoomen en pannen met de muis; selecteren met een klik (Shift-klik nog niet); de rode en blauwe pijl slepen; Ctrl+Z; G vrij; G annuleren met de rechtermuisknop; G, X, 2, Enter; de kubus in het spookvak zetten met G en getypte afstanden.
- *Reset stap* zet de kubus terug en laat de interface dicht; *Vrij spelen* en *Terug naar leerpad*; *Vorig hoofdstuk* houdt alles open wat al geleerd is.
- Voortgang op schijf en twee voortgangskaarten.

Waar de test het beeld **direct** zet in plaats van met de muis: de assen-stappen (vooraanzicht, zijaanzicht, bovenaanzicht) en het bekijken van de stippen. Dat test de controle, niet hoe moeilijk het met de muis is. Dat moet jij beoordelen.

## 4. Bevindingen tijdens het bouwen

| # | Bevinding | Gevolg |
|---|---|---|
| F1 | De object-pijlen (Move gizmo) tekent Blender alleen als ook `show_gizmo_context` aan staat (`transform_gizmo_3d.cc`). [Zeker] | De motor zet die vlag mee aan zodra er een object-gizmo ontgrendeld is. |
| F2 | De gizmo-sneltoetsen staan in Blender op "elke modifier". [Zeker] | Het register kent `elke_modifier: true`. |
| F3 | Muis omhoog slepen met de middelste muisknop = van onderen kijken. [Zeker, gemeten] | Hints in H01 noemen de juiste richting. |
| F4 | Wie de X-as horizontaal heeft, kijkt al langs de Y-as. | Y-as-stap aangepast (D-32). |
| F5 | Een vaste pan-afstand is na inzoomen veel te groot. | Relatief aan de kijkafstand (D-33). |
| F6 | Timers die niet `persistent` zijn, verdwijnen bij *Reset stap* (bestand laden). [Zeker] | Motor-tik en testtimer zijn persistent. |
| F7 | Gesimuleerde invoer moet in een menselijk tempo komen; getypte cijfers tijdens G lopen via het teken (unicode), niet via de toetscode. [Zeker] | Alleen relevant voor de tests. |
| F8 | Een schermafdruk tijdens de test was één keer verschoven en één keer zwart (venster bedekt?). | De test herhaalt de afdruk en meldt een zwart venster apart. |

## 5. Jouw speelronde (checklist)

Speel H01 en H02 met een gewone muis. Let vooral op wat de test niet kan beoordelen.

1. Start `Start.bat`. Zie je de demo (assen die groeien), daarna de naamvraag? Typ je naam en klik *Beginnen*.
2. Lees je de ondertitels makkelijk? Te snel, te langzaam, te groot, te klein?
3. Stap Draaien: werkt alleen de middelste muisknop? Probeer F3, spatie, Tab en Shift+A: er mag niets gebeuren.
4. Stap Onderkant: lukt het om onder het grid te kijken? Is de hint duidelijk?
5. Stap Schuiven (Shift + middelste muisknop): is de afstand die nodig is redelijk?
6. Assen: X horizontaal, kwartslag voor Y, van boven voor Z. Is dat met de muis goed te doen, of te precies (marge nu 15–20°)?
7. Spot de stippen: te makkelijk, te moeilijk?
8. Aan het eind van H01: gaat de map met de voortgangskaart open? Ziet de kaart er goed uit voor Canvas?
9. H02: lukt het selecteren, de rode pijl slepen, Ctrl+Z, G, annuleren en G + X?
10. Spookvak: is 0,2 m speling goed te halen?
11. Probeer *Reset stap*, *Hint*, *Herhaal uitleg*, *Vrij spelen* en *Vorig hoofdstuk*.
12. Rechtsklik op een knop in de balk: het kleine Blender-menu (D-26) verschijnt; verder mag er niets open kunnen.

Opnieuw beginnen: sluit Blenama4D en verwijder `%APPDATA%\Blenama4D\voortgang.json`.

## 6. Niet geverifieerd

- De naamvraag met echt toetsenbord typen [Waarschijnlijk werkt het; in de test staat de naam al in de voortgang].
- Op een studentenlaptop met een andere schermschaal of resolutie [Waarschijnlijk goed: tekstgrootte volgt de DPI van Blender].
- Gedrag met een touchpad (D-23: niet beloofd).
- Afspelen van audio via de geluidskaart (er is nog geen audio).
