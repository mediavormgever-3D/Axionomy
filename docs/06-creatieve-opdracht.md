# Creatieve opdracht en lokale AI-blik

Aan het eind van elk hoofdstuk maakt de student zelf iets en kan die om een tip vragen. Dit is alleen formatief: de student begeleidt er het eigen leren mee. Docenten beoordelen elders, in integrale opdrachten bij andere cursussen. Zie D-70 tot en met D-73.

## Wat de student ziet

1. Na de terugblik klikt de student op Verder. Het hoofdstuk staat dan al op klaar; de opdracht houdt niets tegen.
2. De kaart toont de opdracht. Bovenin staan Geef me een tip, Herhaal opdracht en Volgend hoofdstuk.
3. Geef me een tip kijkt eerst naar de scene. Ontbreekt daar iets, dan volgt meteen die tip.
4. Is de scene in orde en is het AI-pakket er, dan kijkt een klein model mee. De student kan intussen doorwerken. Bij een duidelijk nee komt de tip die daarbij hoort, met de zin "De computer kan het mis hebben. Jij beslist."
5. Zonder pakket, of als het niet lukt, krijgt de student een vraag om zelf te kijken.
6. Volgend hoofdstuk bewaart het werk als beeld en als .blend in Afbeeldingen\Blenama4D\Eigen werk.

Er gaat niets naar de voortgang of de voortgangskaart. Het beeld voor het model wordt na gebruik gewist.

## Een opdracht schrijven

De bron staat in `tools/feedback/creatief_bron.yaml`. Draai daarna:

```bash
python -I -X utf8 tools/feedback/schrijf_creatief.py
```

Dat maakt per hoofdstuk `creatief.yaml` en zet de teksten achter in `teksten.nl.yaml` en `teksten.en.yaml`. Zo staan ze ook op de inspreeksite.

```yaml
h09-meer-vormen:
  scene: leeg          # leeg, begin of houden
  weergave: MATERIAL   # hoe het model kijkt: SOLID, MATERIAL of RENDERED
  controles:
    - {id: vormen, scene: {objecten: {soort: MESH, minimaal: 2}}}
    - {id: dak, beeld: "Does the building have a roof?"}
  nl:
    creatief: {waarom: ["..."], hoe: ["..."]}
    creatief_vormen: ["De tip als deze controle niet klopt."]
    creatief_dak: ["Ik zie nog geen dak. Klopt dat? ..."]
    creatief_zelf: ["Wat de student zelf bekijkt als er geen model is."]
    creatief_af: ["Als alles klopt: een compliment en een volgend idee."]
  en: {}               # dezelfde sleutels
```

Regels:

- Een tip gebruikt alleen wat de student in dat hoofdstuk al kent.
- Controles op de scene komen eerst, in de volgorde van de lijst. Beeldvragen komen daarna en stoppen bij het eerste duidelijke nee.
- Controles noemen geen objectnaam, want de student kiest eigen namen. De controles staan in `leerpad/engine/creatief_data.py`.
- Beeldvragen zijn Engelse ja/nee-vragen over wat te zien is. Controleer wat de scene kan weten met de scene, niet met het model.
- Een tip op basis van het beeld is voorzichtig geformuleerd: "Ik zie nog geen ... Klopt dat?"
- Geen cijfer, geen oordeel over de student.

## Het AI-pakket

`python -I -X utf8 tools/feedback/maak_ai_map.py --zip` maakt de map `ai/` en `dist/Blenama4D-AI-pakket-<versie>.zip`. Uitgepakt staat `ai` naast `Start.bat`. Met `python tools/zip/maak_zip.py --met-ai` zit het in de hoofdzip.

- Model: imajev 2B Q4_K_M met mmproj (Apache-2.0), server: llama.cpp b12068 (MIT). Samen 2,0 GB.
- Instellingen staan in `ai/ai.json`. Een eigen `%APPDATA%\Blenama4D\ai.json` gaat daaroverheen, bijv. het adres van een werkplek op school.
- De server draait op lage prioriteit, is alleen lokaal bereikbaar, stopt na 5 minuten zonder vraag en stopt ook als Blender crasht.
- Bij minder dan 3 GB vrij werkgeheugen start het model niet; de student kijkt dan zelf.

## Meten en trainen

Alles staat in `tools/feedback`; de uitkomsten staan in `testresultaten/feedback` (niet in git).

| Script | Doel |
|---|---|
| `maak_testset.py` | 20 testscènes met vooraf vastgelegde antwoorden |
| `meet.py`, `meet_jev.py`, `analyseer.py` | Gemma en imajev meten op die testset |
| `leerpad/tests/gui_creatief_meting.py` | Dezelfde scènes via de echte route in Blender |
| `maak_trainset.py`, `train_eenpass.py` | Eigen laagjes trainen op renders uit Blender |
| `ai_meet_snelheid.py` | Staat in het pakket als `Meet-snelheid.bat`, voor een echte studentenlaptop |
