# Verdieping per onderwerp

Na een hoofdstuk kan een student dieper op het onderwerp ingaan, of gewoon doorgaan met de leerlijn. Dit is een proef in H17, H26 en H41 (D-74). Geen enkel hoofdstuk rekent op een verdieping.

## Wat de student ziet

- Bovenin de balk staat de knop Verdieping, naast Hoofdstukken. Daarin staan de verdiepingen van elk hoofdstuk waar de student aan begonnen is, ook van eerdere hoofdstukken.
- De terugblik van het hoofdstuk noemt de knop.
- Een verdieping werkt als een kort hoofdstuk: stappen, hints, controles, stem en twee talen. Terug naar leerpad staat altijd in de balk.
- Na afloop mag de student nog rondkijken in de scene. Terug naar leerpad brengt de student precies terug: dezelfde stap of creatieve opdracht, de eigen scene en dezelfde interface.

## Vier soorten

| `soort` | In het menu | Waarvoor | Voorbeeld |
|---|---|---|---|
| `techniek` | Meer gereedschap | Wat de leerlijn oversloeg | H17: het menu Alt+E |
| `workflow` | Workflow | Hoe vakmensen een project aanpakken | H26: driepuntsbelichting |
| `best_practice` | Best practice | Wat werkt, en waarom | H17: een afgebroken Extrude laat vlakken achter |
| `inspiratie` | Inspiratie | Wat er allemaal mogelijk is, om uit elkaar te halen | H41: drie ballen, drie gewichten |

## Een verdieping maken

Maak `lessen/<hoofdstuk>/verdieping/<naam>/` met dezelfde bestanden als een hoofdstuk:

```yaml
# les.yaml
titel: Eerst grof, dan fijn
leerdoel: Je werkt van de grote vorm naar de details.
soort: workflow           # techniek, workflow, best_practice of inspiratie
minuten: 8
volgorde: 2               # plek in het menu
weergave: MATERIAL        # optioneel, net als uit, render en beginbeeld
voorbeeld: voorbeeld.py   # optioneel: bouwt een scene, met een functie bouw()
beginscene:
  - {soort: kubus, naam: Cube, plek: [0, 0, 1]}
stappen:
  - id: grof
    tekst: grof
    klaar_als: {mesh_breedte: {object: Cube, as: X, minimaal: 3.5}}
    hint: {na_seconden: 45, tekst: grof_hint}
  - id: slot
    tekst: slot
    klaar_als: {knop: verder}
```

De teksten staan in `teksten.nl.yaml` en `teksten.en.yaml`, net als bij een hoofdstuk; de Engelse heeft ook `_les` met titel en leerdoel. De inspreeksite toont de zinnen vanzelf.

Regels:

- Alleen gewone stappen; geen eindopdracht, terugblik of demo. De validator controleert dat.
- De laatste stap is een `knop: verder` met een korte samenvatting, en bij inspiratie een "probeer dit eens".
- Eén nieuw ding per stap, net als in de leerlijn. Alles uit het hoofdstuk zelf staat al open.
- Een nieuw UI-element (`nieuw:`) staat alleen tijdens de verdieping open. Het moet wel in `lessen/_ui_register.yaml` staan.
- Een nieuwe lamp heeft in Blender Radius 0, en een `licht` in de beginscene dus ook.
- Geen materiaal van anderen zonder licentie. Voorbeeldscenes bouwt `voorbeeld.py`, dus ze staan als tekst in git.

## Hoe het is gebouwd

- `lesloader.laad_verdiepingen` zet ze in `les["_verdiepingen"]`, met als id `h17-extruderen/gang`.
- `motor.start_verdieping` bewaart de scene in `verdieping-terug.blend` en zet `motor.verdieping`. Vanaf dan wijst `motor.les` naar de verdieping, dus de rest van de motor werkt gewoon door.
- `motor.ontgrendeld` telt `verdieping_nieuw` erbij. Dat komt niet in de voortgang, en `voortgang["huidig"]` blijft op de leerlijn staan.
- `voortgang.hoofdstuk` houdt een id met een `/` apart bij in `voortgang["verdiepingen"]`. De voortgangskaart leest die niet.
- De test is `leerpad/tests/gui_verdieping.py`: elke verdieping met echte toetsen, terugkeren, taal wisselen, Reset stap, springen en later terugkomen vanuit een ander hoofdstuk.
