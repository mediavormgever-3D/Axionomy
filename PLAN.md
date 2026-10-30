# PLAN – Blender Leerpakket

*Versie 0.1, concept, 30-10-2026. Status: **wacht op akkoord van Kevin**. Er is nog geen code gebouwd.*

Lees eerst `docs/00-bronanalyse.md` (wat er technisch kan) en daarna dit plan (wat we gaan doen).
Elke ontwerpkeuze staat met reden in `DECISIONS.md` (D-01, D-02, ...).
Zekerheidslabels: **[Zeker]**, **[Waarschijnlijk]**, **[Giswerk]**.

Twee woorden die in dit plan steeds terugkomen:
- **Bouwfase 0–4**: de ontwikkelfasen met een goedkeuringspoort (§4).
- **Leerfase 1–11**: de delen van het curriculum voor de student (§5).

---

## 1. Het idee in het kort

De student start `Start.bat` en ziet een lege 3D-ruimte met een grid. Bovenin staat een smalle **leerpadbalk** van ons (hoofdstuk, voortgang, *Hint*, *Herhaal uitleg*, *Reset stap*, *Vorig hoofdstuk*). Verder is er niets te zien. Een stem en ondertitels leggen uit. De motor kijkt mee: pas als de student echt heeft gedaan wat er gevraagd werd, gaat de volgende stap open. Stap voor stap verschijnt de echte Blender-interface, tot alles open is.

---

## 2. Architectuur

### 2.1 Mappen

```
Blenema4D/                     ← projectroot (zie D-01)
├─ app/                        # officiële portable Blender 5.2.x LTS (niet in git, D-02)
├─ app_template/               # dunne schil: de app-template die Blender opstart (D-03)
│  └─ <Pakketnaam>/
│     ├─ __init__.py           #   laadt het pakket leerpad/ en roept register() aan
│     ├─ startup.blend         #   lege scene + layouts (gegenereerd door tools/bouw_startup.py)
│     └─ userpref.blend        #   keymap- en app-voorkeuren (gegenereerd)
├─ leerpad/                    # de lesmotor (Python, GPL-3.0-or-later, D-13)
│  ├─ engine/
│  │  ├─ lesloader.py          #   leest en valideert lessen/
│  │  ├─ ui_register.py        #   UI-ID → hoe je het toont/verbergt (§2.4)
│  │  ├─ onthulling.py         #   past de set ontgrendelde UI-ID's toe
│  │  ├─ sneltoetsen.py        #   keymap-whitelist (D-06)
│  │  ├─ predicaten.py         #   "is de stap gelukt?" (§2.5)
│  │  ├─ stappen.py            #   toestandsmachine hoofdstuk/stap
│  │  ├─ vangnet.py            #   hint, herhaal, reset, terug, scene-herstel
│  │  ├─ voortgang.py          #   opslaan/laden/exporteren (§2.7)
│  │  ├─ demo.py               #   speelt preview-demo's af
│  │  └─ audio.py              #   afspelen via aud
│  ├─ ui/
│  │  ├─ leerpadbalk.py        #   vervangt de inhoud van de Topbar (D-05)
│  │  ├─ ondertitels.py        #   ondertitels en uitlegkaart in de viewport (gpu/blf)
│  │  └─ aanwijzen.py          #   pijlen, highlights, 3D-markeringen
│  ├─ platform/windows/        #   paden, gebruikersnaam, map openen (D-14)
│  ├─ vendor/yaml/             #   PyYAML, pure-Python (MIT) (D-09)
│  └─ tests/
├─ lessen/                     # alleen DATA, geen logica
│  ├─ _ui_register.yaml        #   catalogus van alle UI-ID's
│  ├─ h01-ruimte/
│  │  ├─ les.yaml              #   stappen, ontgrendelingen, predicaten
│  │  ├─ teksten.nl.yaml       #   alle zinnen (bron voor ondertitels én stem)
│  │  ├─ demo.py               #   preview-demo (keyframes op de scene)
│  │  └─ audio/                #   gegenereerd, één bestand per zin
│  └─ h02-kubus/ ...
├─ tools/                      # alleen tijdens ontwikkeling
│  ├─ stem/                    #   TTS-pipeline + lexicon.yaml + cache
│  ├─ valideer_lessen.py
│  ├─ bouw_startup.py          #   maakt startup.blend/userpref.blend reproduceerbaar
│  └─ bouw_pakket.py           #   maakt de portable zip
├─ docs/
├─ source files/               # jouw Blender-bron (niet in git)
├─ Start.bat
└─ PLAN.md  DECISIONS.md  CHANGELOG.md
```

Wat afwijkt van jouw richtlijn: de map `app_template/` is erbij gekomen. Blender zoekt een app-template op een vaste plek in een scriptmap; deze schil wijst naar `leerpad/`, zodat jouw mappenstructuur verder intact blijft (D-03).

### 2.2 Opstarten

```
Start.bat
  ├─ zet BLENDER_USER_RESOURCES = %APPDATA%\<Pakketnaam>\blender   ← per student, nooit de normale Blender-map
  ├─ zet BLENDER_SYSTEM_SCRIPTS = <pakketmap>\app_template_scripts ← hier vindt Blender onze app-template
  └─ start app\blender\blender.exe --app-template <Pakketnaam>
        └─ app_template/__init__.py → leerpad.register()
              ├─ voorkeuren vastzetten (niet opslaan, geen splash, geen hoeken splitsen, ...)
              ├─ keymap-whitelist toepassen
              ├─ voortgang laden → juiste hoofdstuk en stap
              └─ onthulling toepassen → alleen wat al ontgrendeld is
```

Waar de voortgang precies staat (lokaal profiel, roaming profiel of netwerkschijf) hangt af van jouw antwoord op **vraag 3**. **[Zeker]** dat de mechanismen bestaan (bronanalyse §4). **[Waarschijnlijk]** dat het zonder adminrechten werkt: er is geen installatie, geen registry en geen schrijfactie in de pakketmap.

### 2.3 Hoe een hoofdstuk eruitziet (data, geen code)

`les.yaml` (ingekort voorbeeld uit H02):

```yaml
id: h02-kubus
titel: De kubus
leerdoel: Je weet wat een object is en je kunt het selecteren en verplaatsen, ook precies langs één as.
vereist: [h01-ruimte]
demo: demo.py
stappen:
  - id: selecteren
    tekst: selecteren                  # sleutel in teksten.nl.yaml
    nieuw: toets.selecteer_klik        # precies één nieuw ding (de validator dwingt dit af)
    aanwijzen: {object: Kubus}
    vereist_scene: {bestaat: Kubus}    # klopt dit niet meer? → vangnet
    klaar_als: {geselecteerd: Kubus}
    hint: {na_seconden: 25, tekst: selecteren_hint}

  - id: rode-pijl
    tekst: rode_pijl
    nieuw: gizmo.verplaats
    klaar_als:
      alle:
        - {verplaatst: {object: Kubus, as: X, minimaal: 1.0}}
        - {niet_verplaatst: {object: Kubus, assen: [Y, Z]}}
```

`teksten.nl.yaml`: elke regel is één ondertitel én één audiofragment.

```yaml
selecteren:
  waarom:
    - "Voordat je iets met de kubus kunt doen, moet Blender weten wélk object je bedoelt."
  hoe:
    - "Klik met de linkermuisknop op de kubus."
    - "Zie je de oranje rand? Dat betekent: geselecteerd."
selecteren_hint:
  - "Wijs met je muis precies op de kubus en klik één keer links."
```

De validator controleert onder andere: elk hoofdstuk heeft een leerdoel, eindopdracht en terugblik; elke stap heeft hoogstens **één** `nieuw`-element; elke tekst heeft eerst `waarom` en dan `hoe`; elke UI-ID en elk predicaat bestaat; elke tekstsleutel bestaat. De didactische regels uit jouw opdracht zijn zo **regels in het schema** geworden (D-16).

### 2.4 UI-register: waarom lessen nooit code nodig hebben

Een les zegt alleen *wát* er open moet (`gizmo.verplaats`), niet *hoe*. Het register `lessen/_ui_register.yaml` koppelt elke ID aan een van ongeveer tien **mechanismen** die de motor één keer kent:

| Mechanisme | Voorbeeld-ID | Wat de motor doet |
|---|---|---|
| `overlay` | `overlay.as_x` | `space.overlay.show_axis_x = True` |
| `regio` | `regio.view3d.toolbar` | `space.show_region_toolbar = True` |
| `gizmo` | `gizmo.verplaats` | `space.show_gizmo_object_translate = True` |
| `toets` | `toets.verplaats_G` | keymap-items op de whitelist zetten |
| `gereedschap` | `gereedschap.move` | tool zichtbaar in de Toolbar |
| `menu` | `menu.add.mesh.cube` | menu-item tonen in onze `draw()`-vervanging |
| `panel` | `panel.object.transform` | panel registreren of tonen |
| `properties_tab` | `properties_tab.object` | `show_properties_object = True` |
| `layout` | `layout.viewport_outliner` | naar een vooraf gebouwde layout wisselen |
| `leerpadknop` | `leerpadknop.beginbeeld` | knop in de leerpadbalk tonen |

Een nieuw hoofdstuk met bestaande mechanismen = alleen YAML schrijven. Alleen als een hoofdstuk een **nieuw soort** interface nodig heeft (bijv. later de Node Editor-zijbalk), komt er één mechanisme bij in de motor. Dat meld ik dan vooraf. **[Waarschijnlijk]** dat tien mechanismen tot en met leerfase 4 volstaan; daarna **[Giswerk]**.

### 2.5 Predicaten: controleerbaar en robuust

Een predicaat is een kleine controle op de **toestand**, niet op welke knop is ingedrukt (D-07). De motor controleert 5× per seconde en na elke scenewijziging.

| Soort | Voorbeelden |
|---|---|
| Kijken (viewport) | `kijkrichting_veranderd`, `kijkt_van_onder`, `kijkt_langs_as`, `afstand_veranderd`, `punt_in_beeld` |
| Objecten | `bestaat`, `geselecteerd`, `actief`, `verplaatst`, `gedraaid`, `geschaald`, `aantal`, `ouder_is` |
| Modus | `modus_is: EDIT` |
| Algemeen | `eigenschap: {pad: "objects['Kubus'].location.z", groter_dan: 1}`: veilig pad-lezen, geen `eval` |
| Gebeurtenis | `ongedaan_gemaakt` (via `undo_post`), `leerpadknop_gebruikt`, `knop: verder` |
| Combinaties | `alle`, `een_van`, `niet` |

Met de algemene `eigenschap` kun je ook later (keyframes, materialen, modifiers) veel controleren zonder nieuwe code. **[Waarschijnlijk]**

### 2.6 Vangnet

| Knop/functie | Werking |
|---|---|
| **Hint** | Verschijnt vanzelf na X seconden zonder voortgang (per stap instelbaar), en is altijd aan te klikken. Echte "stilstand" (geen muis- of toetsbeweging) meten we met een onzichtbare modale operator die invoer alleen doorlaat. **[Waarschijnlijk]** Werkt dat niet stabiel, dan valt de motor terug op "tijd sinds begin stap". |
| **Herhaal uitleg** | Speelt de tekst en stem van de stap opnieuw af. |
| **Reset stap** | Bij het begin van elke stap maakt de motor een momentopname van de scene. Reset laadt die terug, zonder de interface te wijzigen (D-11). |
| **Vorig hoofdstuk** | Gaat naar het vorige hoofdstuk. Wat al ontgrendeld was, blijft ontgrendeld. |
| **Beginbeeld** | Zet de viewport terug naar de startweergave ("ik ben verdwaald"). |
| **Scene-bewaking** | Elke stap heeft `vereist_scene`. Heeft de student de kubus verwijderd of te ver teruggedraaid met Ctrl+Z, dan zegt de motor dat vriendelijk en biedt hij *Reset stap* aan. Voltooide stappen worden nooit ongedaan gemaakt door Undo. |

### 2.7 Voortgang

- Eén JSON-bestand per student, met schemaversie, in de gebruikersmap van het pakket. Opslaan na elke voltooide stap en bij afsluiten. Atomisch schrijven (eerst naar tijdelijk bestand, dan vervangen) en de vorige versie als back-up bewaren (D-12).
- Inhoud per hoofdstuk: status, voltooide stappen, aantal hints en resets, tijd en datum.
- **Export:** knop *Voortgang exporteren* plus een script `tools/voortgang_overzicht.py` dat een map met exports omzet naar één CSV-overzicht voor jou. Waar die exports moeten landen, hangt af van **vraag 4**.

### 2.8 Wat de student ziet: leerpadbalk, ondertitels, aanwijzen

- **Leerpadbalk** (bovenaan, in plaats van Blenders eigen Topbar-inhoud; D-05): titel, *stap 3 van 9*, knoppen. Het zijn echte Blender-knoppen, dus klikken werkt betrouwbaar.
- **Ondertitels** onderin de viewport, groot en goed leesbaar, met de zin die op dat moment wordt uitgesproken.
- **Uitlegkaart** (optioneel uitklapbaar) met de hele uitleg van de stap.
- **Aanwijzen:** een pulserende pijl of rand rond een regio, rood oplichten (`alert`) voor een nieuw menu-item of een nieuwe knop, en in 3D een oplichtende as of punt. Bij elk nieuw element noemen we de Engelse naam ("dit heet de **Toolbar**").

### 2.9 Preview-demo's

- `demo.py` per hoofdstuk zet keyframes op tijdelijke objecten in de bestaande scene, met tijdcodes voor tekst en stem.
- De motor speelt hem af met de interface zoals de student die op dat moment heeft. Na afloop verdwijnt alles wat de demo heeft gemaakt, en de scene staat weer op de beginstand van het hoofdstuk.
- Altijd overslaan (*Esc* of de knop *Demo overslaan*) en opnieuw bekijken (knop *Bekijk demo*).
- `leerpad/engine/demo.py` levert hulpfuncties (`springen`, `draaien`, `knijpen`, `buigen`, `verschijn`), zodat een demo in ongeveer twintig regels te schrijven is.

### 2.10 Stem-pipeline

- **Tekst is de bron.** `teksten.nl.yaml` → lexicon toepassen → TTS → één audiobestand per zin (D-10).
- **Cache op hash** van (stemengine + stemnaam + lexiconversie + zin): alleen gewijzigde zinnen worden opnieuw ingesproken.
- `tools/stem/lexicon.yaml` met uitspraakregels voor Blender-termen, per engine (SSML `<lang xml:lang="en-US">` of fonemen).
- Synchronisatie per zin: de ondertitel wisselt op het moment dat het volgende fragment begint. Woordtiming is niet nodig.
- In het pakket alleen de gegenereerde audio (bijv. Ogg). Geen TTS, geen internet.

### 2.11 Vrij spelen (sandbox)

Na elk hoofdstuk de knop *Vrij spelen*: een schone scene met precies de gereedschappen die tot dan toe zijn ontgrendeld, zonder opdrachten. *Terug naar leerpad* brengt de student terug waar hij of zij was.

---

## 3. Testaanpak

| Laag | Wat | Hoe |
|---|---|---|
| Schema | Elke les valideert | `tools/valideer_lessen.py`, draait in Blenders eigen Python (dus ook bij een docent zonder extra installatie) |
| Logica (headless) | Ontgrendelen, predicaten, voortgang opslaan/laden, corrupte voortgang herstellen | `blender -b ... --python leerpad/tests/run.py` |
| Scenario's | Simuleer de juiste handeling → stap gaat open; simuleer een verkeerde → stap blijft dicht | GUI-Blender met een testscript dat zichzelf afsluit (viewport-predicaten hebben een echt venster nodig) |
| Sluiproutes | Na elke stap: lijst álle actieve keymap-items en vergelijk met de whitelist. F3/spatie (`wm.search_menu`) moet dicht zijn tot ontgrendeld. | automatisch, **met venster**: headless bouwt Blender geen keymaps op [Zeker, bronanalyse §3b] |
| Gevaren | Kubus verwijderd, Ctrl+Z voorbij de stap, venster verkleind, hoofdstuk herhaald, Blender hard afgesloten | automatisch waar mogelijk, anders checklist |
| Visueel | Screenshots via `screen.screenshot`, die ik zelf bekijk | automatisch **[Giswerk]** dat dit vanuit een testscript werkt |
| Handmatig | Per hoofdstuk een checklist: *wat moet ik doen, wat moet ik zien* | `docs/testen/hXX-checklist.md` |

Didactische kwaliteit, tempo, toon en "gevoel" kan ik **niet** beoordelen; dat blijft jouw poort.

---

## 4. Bouwfasen en poorten

### Bouwfase 0 – Onderzoek en plan (nu)

| Stap | Oplevering | Status |
|---|---|---|
| 0.1 | `docs/00-bronanalyse.md` | klaar |
| 0.2 | `PLAN.md`, `DECISIONS.md`, `CHANGELOG.md` | concept, wacht op jou |
| 0.3 | **Proof of concept UI-onthulling**: `Start.bat` + minimale app-template. (a) Alleen viewport + grid, verder niets; (b) één ding ontgrendelen (bijv. de X-as en draaien met de middelste muisknop); (c) automatische controle van sneltoetsen en F3; (d) screenshots. Verslag in `docs/01-poc-onthulling.md`, met een korte checklist voor jou. | nodig: vraag 1 en 2 |
| 0.4 | **Stemtest**: dezelfde proefzinnen met minimaal drie engines (Piper lokaal, een neurale cloudstem zoals Azure, een commerciële zoals ElevenLabs), een luisterpagina en een vergelijking (Engelse termen, natuurlijkheid, tempo, kosten, licentie) met advies. Verslag in `docs/02-stemtest.md`. | nodig: vraag 5 |
| 0.5 | **Poort:** jouw akkoord op het plan, de PoC en je stemkeuze | |

### Bouwfase 1 – Motor + vertical slice (H01 en H02)

1. Skelet, `Start.bat`, app-template, `bouw_startup.py`
2. UI-register, onthulling, keymap-whitelist
3. Stappenmotor, predicaten, scene-bewaking
4. Leerpadbalk, ondertitels, aanwijzen
5. Voortgang, hint, reset, terug, export
6. Stem-pipeline + afspelen, demo-speler
7. **H01 De ruimte** → *tussenpoort: jij speelt H01* (zo bouw ik H02 niet vóór H01 is goedgekeurd)
8. **H02 De kubus** + testrapport + checklists → *poort: jij speelt H01–H02 en keurt goed*

Definition of done: jouw lijst in §12 van de opdracht, plus: alle automatische tests groen, en een testrapport dat eerlijk noemt wat handmatig moet.

### Bouwfase 2 – Fundament (tot en met eerste render en eerste animatie)

Blokken van ongeveer vijf hoofdstukken, poort per blok. Zie vraag 7 over de volgorde.

### Bouwfase 3 – Volledig traject

UV, materialen verdiept, sculpting, geometry nodes, simulaties, afwerking. Poort per blok.

### Bouwfase 4 – Verpakken

`bouw_pakket.py` → zip; testprotocol voor de schoolpc's (incl. een account zonder adminrechten); docentenhandleiding (*hoofdstuk toevoegen*, *voortgang bekijken*); Ansible-notities. Daarna pas macOS (`platform/macos/`).

---

## 5. Curriculum-voorstel (leerfasen 1–11)

*Voorstel, jij keurt de indeling goed. Per hoofdstuk: leerdoel · nieuwe UI · eindopdracht. Alleen H01 en H02 zijn uitgewerkt tot op stapniveau; de rest is bewust grof.*

### Leerfase 1 – Oriëntatie

#### H01 De ruimte
**Leerdoel:** Je weet dat 3D drie richtingen heeft (X, Y, Z), dat het grid de vloer is en waar de oorsprong is. Je kunt rondkijken: draaien, zoomen en schuiven.
**Demo (~25 s):** De lege ruimte. Het grid verschijnt als vloer. Vanuit het midden schieten drie gekleurde lijnen weg. Stem: "Dit is een lege 3D-wereld. Hier kan straks van alles staan… maar eerst leer je hoe je hier rondkijkt."

| # | Stap | Nieuw (precies één) | Klaar als | Aanname |
|---|---|---|---|---|
| 1 | Welkom: je scherm is plat, maar hierachter zit ruimte | – | knop *Verder* | Zie vraag 8 |
| 2 | Rondkijken: middelste muisknop ingedrukt houden en slepen (**Orbit**) | `toets.orbit` | kijkrichting ≥ 30° veranderd | Elke pc heeft een muis met een klikbaar scrollwiel (vraag 6) |
| 3 | Het grid is de vloer: kijk er eens onder | – (concept) | je kijkt van onderaf | Het grid is van onderaf zichtbaar **[Waarschijnlijk]** |
| 4 | Zoomen met het scrollwiel (**Zoom**) | `toets.zoom` | afstand ≥ 40% veranderd | |
| 5 | Schuiven: Shift + middelste muisknop (**Pan**) | `toets.pan` | kijkpunt ≥ 1 m verschoven | Shift+muisknop is de eerste combinatie; kan lastig zijn |
| 6 | Verdwaald? Knop *Beginbeeld* | `leerpadknop.beginbeeld` | knop gebruikt | |
| 7 | De rode lijn: de **X-as**, links ↔ rechts | `overlay.as_x` | X-as loopt horizontaal over je scherm | |
| 8 | De groene lijn: de **Y-as**, voor ↔ achter | `overlay.as_y` | je kijkt langs de Y-as | |
| 9 | De blauwe lijn: de **Z-as**, omhoog. In Blender is Z "boven". | `overlay.as_z` | je kijkt recht van boven | Z-as staat in Blender standaard uit **[Zeker]** |
| 10 | Waar ze kruisen: de **oorsprong** (0, 0, 0) | `aanwijzen.oorsprong` | oorsprong midden in beeld, dichtbij | |
| 11 | **Eindopdracht** "Spot de stippen": drie zwevende stippen (getekend, geen objecten) op bekende coördinaten. Bekijk ze één voor één van dichtbij. | – | alle drie bekeken | De scene blijft echt leeg |
| 12 | Terugblik + uitnodiging *Vrij spelen* | – | knop | |

#### H02 De kubus
**Leerdoel:** Je weet wat een object is (een ding met een eigen plek in de ruimte). Je kunt het selecteren en verplaatsen, ook precies langs één as.
**Demo (~30 s):** volgens jouw voorbeeld. De kubus verschijnt, draait, springt, krimpt en buigt. "…maar we beginnen eerst met de kubus te verplaatsen."

| # | Stap | Nieuw | Klaar als | Aanname |
|---|---|---|---|---|
| 1 | Een **object**: een ding met een eigen plek. Loop eromheen. | – (concept; draaien is herhaling) | ≥ 45° rond de kubus gedraaid | |
| 2 | Selecteren: linkermuisknop. Oranje rand = geselecteerd. | `toets.selecteer_klik` | Kubus geselecteerd | Standaard: links klikken = selecteren |
| 3 | De pijlen (**Move gizmo**): rood, groen en blauw zijn de assen uit H01. Sleep de rode. | `gizmo.verplaats` | ≥ 1 m langs X, niet langs Y/Z | Zie vraag 9: eerst pijlen, dan G |
| 4 | Zet de kubus omhoog met de blauwe pijl | – (herhaling) | Z ≥ 1 m | |
| 5 | Oeps? **Ctrl+Z** = ongedaan maken. Fouten maken mag. | `toets.undo` | Undo gebruikt | |
| 6 | De snelle manier: **G** (*Grab*), muis bewegen, links klikken | `toets.verplaats_G` | vrij verplaatst (over ≥ 2 assen tegelijk) | Zo onderscheiden we G van de pijlen **[Waarschijnlijk]** |
| 7 | Toch niet? Rechtermuisknop of Esc = annuleren | – (zit al in G) | verplaatsing gestart (zichtbaar in `Window.modal_operators`) en gestopt zonder dat de kubus is verplaatst | Detectie **[Waarschijnlijk]**; anders knop *Verder* |
| 8 | G en dan **X**, **Y** of **Z**: precies langs één as | – (asbeperking, hoort bij G) | ≥ 1 m langs precies één as via G | |
| 9 | **Eindopdracht:** zet de kubus in het spookvak (een doorzichtige doelkubus op een vaste plek) | – | afstand < 0,15 m | |
| 10 | Terugblik + *Vrij spelen* | – | knop | |

#### H03 Standpunten
Leerdoel: aanzichten (voor, zij, boven) en het verschil tussen perspectief en orthografisch · UI: numpad 1/3/7/5 of de navigatie-gizmo · Eindopdracht: zet de kubus "precies" in drie aanzichten op een doel.

### Leerfase 2 – Objecten
| H | Titel | Leerdoel | Nieuwe UI | Eindopdracht |
|---|---|---|---|---|
| 04 | Draaien | Rotatie rond een as, graden | R, R+as | Draai een pijl naar een doel |
| 05 | Schalen | Schaalfactor, uniform vs. per as | S, S+as | Maak van een kubus een plank |
| 06 | De Toolbar | Gereedschap als alternatief voor sneltoetsen | **Toolbar** (Move/Rotate/Scale) | H04–05 met de muis |
| 07 | Het draaipunt | Origin, 3D Cursor, pivot | Pivot-keuze in de header (**eerste header-element**) | Laat een deur scharnieren |
| 08 | Wereld vs. lokaal | Global/Local-oriëntatie | Transform Orientation | Schuif een gedraaide plank langs zijn eigen as |
| 09 | Meer vormen | Primitieven; dupliceren; verwijderen | **Add-menu** (Shift+A), Shift+D, X | Bouw een stapel blokken |
| 10 | De Outliner | Alles in de scene is een lijst; namen | **Outliner** | Hernoem en verberg objecten |
| 11 | Exacte getallen | Location/Rotation/Scale als getallen | **Properties, alleen de Object-tab** | Zet objecten op exacte coördinaten |
| 12 | Ouders en kinderen | Hiërarchie, parenten | Ctrl+P, Outliner-boom | Een maan draait mee met een planeet |
| 13 | Groeperen | Collections | Collections in de Outliner | **Fase-project:** sneeuwpop/robot van primitieven |

### Leerfase 3 – Mesh begrijpen
| H | Titel | Kern | Nieuwe UI |
|---|---|---|---|
| 14 | Waar bestaat een model uit? | Vertices, edges, faces | **Edit Mode** (Tab), wireframe |
| 15 | Selecteren in Edit Mode | Vertex/edge/face-modus | 1/2/3, header-knoppen |
| 16 | Vervormen | G/R/S op onderdelen (spiraal) | – |
| 17 | Extruderen | Nieuwe vorm uit een face | E |
| 18 | Loop cuts | Edge loops | Ctrl+R |
| 19 | Insetten | Rand binnen een face | I |
| 20 | Bevelen | Echte randen zijn nooit messcherp | Ctrl+B |
| 21 | Normalen | Binnen en buiten | Face Orientation-overlay, Shift+N |
| 22 | Modifiers | Niet-destructief werken | **Modifier-tab**, Subdivision Surface |
| 23 | Spiegelen | Symmetrie | Mirror; Shade Smooth/Flat |
| | **Fase-project:** model een mok | | |

### Leerfase 4 – Kijken en licht
24 Viewport Shading (Solid/Material Preview/Rendered) · 25 De camera (camera view, framing, brandpuntsafstand) · 26 Licht (Point/Sun/Spot/Area) · 27 **Eerste render** (F12, render-venster, afbeelding opslaan) · *Voorstel 27b: Eerste animatie* (Timeline, twee keyframes, afspelen; zie vraag 7).

### Leerfase 5 – Materialen
28 Wat is een materiaal (Base Color, Material-tab) · 29 Roughness en Metallic · 30 Shader Editor-basis (nodes) · 31 Image Texture · 32 Procedurele textures (Noise, ColorRamp).

### Leerfase 6 – UV-mapping
33 Waarom UV's (een doos uitvouwen) · 34 UV Editor en Unwrap · 35 Seams · 36 Textuur aanbrengen en controleren (checker).

### Leerfase 7 – Animatie
37 Tijd: frames en fps · 38 Keyframes verdiept · 39 Graph Editor en easing · 40–42 De 12 animatieprincipes (stuiterende bal, anticipatie, follow-through, arcs) · 43 Rigging-basis (armature, bones, automatic weights).

### Leerfase 8 – Geavanceerd modelleren
44 Sculpting · 45 Retopologie · 46 Curves · 47 Boolean · 48 Hard-surface (bevel-modifier, weighted normals).

### Leerfase 9 – Procedureel
49 Geometry Nodes-intro · 50 Instances (punten verdelen, objecten plaatsen) · 51 Shader nodes verdiept (bump, normal map).

### Leerfase 10 – Simulaties
52 Rigid Body · 53 Cloth · 54 Particles · 55 Vloeistof en rook (zwaar voor de pc; vraag 6).

### Leerfase 11 – Afwerking
56 Eevee vs. Cycles · 57 Compositing · 58 Video Editor · 59 Exporteren (FBX, glTF, OBJ).

---

## 6. Risico's

| Risico | Kans | Gevolg | Maatregel |
|---|---|---|---|
| Sluiproute naar verborgen functies (C-menu's, slepen en neerzetten, onbekende sneltoets) | middel | student "breekt uit" | whitelist (alles dicht tenzij open), automatische keymap-audit per stap, scene-bewaking |
| Bovenbalk niet weg te krijgen | zeker | – | wordt de leerpadbalk (D-05, vraag 2) |
| Blender-update breekt onze `draw()`-vervangingen | middel | UI klopt niet | vastzetten op 5.2 LTS, alle overrides in één module, een test die controleert dat de verwachte klassen bestaan |
| Stilstand-detectie (modale operator) instabiel | middel | hint op het verkeerde moment | terugvallen op "tijd sinds stapstart" |
| Reset via momentopname traag of verstoort de UI | laag–middel | haperen | PoC; alternatief: declaratieve scene per stap |
| AppLocker of antivirus blokkeert `blender.exe` | onbekend | start niet | vraag 3; testen op een echte schoolpc |
| Geen koptelefoons in het lokaal | onbekend | stem stoort | ondertitels zijn volwaardig; stem uit te zetten |
| Zware hoofdstukken (Cycles, vloeistof) te traag | onbekend | frustratie | kleine scenes, lage samples; vraag 6 |
| Stemlicentie staat verspreiding niet toe | middel | opnieuw inspreken | licentie is een harde eis in de stemtest |
| Ik beoordeel didactiek verkeerd | zeker | – | jouw poort per hoofdstuk; ik leg per stap mijn aannames vast |

---

## 7. Open vragen

De vragen die de **volgende stap blokkeren**, staan bovenaan.

1. **Blender-versie.** Tijdens mijn onderzoek verscheen `blender-5.2.3-windows-x64/` in de projectmap. Klopt het dat jij die hebt neergezet, en gebruiken we **5.2.3 LTS** in plaats van 5.2.0 (de versie van de bron)? Mijn advies is ja: het is dezelfde LTS-reeks met alleen bugfixes, en mijn API-controles zijn al op 5.2.3 gedaan (bronanalyse §3b). Mag ik die map in Bouwfase 1 verplaatsen naar `app/blender/`?
2. **Bovenbalk.** Akkoord dat de bovenste balk onze *leerpadbalk* wordt (puur Python), in plaats van een eigen Blender-build die hem echt weghaalt? (bronanalyse §5.2)
3. **Uitrol en opslag.** Waar komt het pakket te staan (bijv. `C:\Leerpakket`, alleen-lezen voor studenten)? Hebben studenten een **roaming profiel** of een **netwerk-homeschijf** (H:)? Werken ze altijd op dezelfde pc? Is er AppLocker of een vergelijkbare beperking?
4. **Voortgang inzien.** Wat werkt voor jou: (a) de student exporteert een bestand en levert het in, (b) het pakket schrijft naar een gedeelde netwerkmap, of (c) jij haalt het op via Ansible?
5. **Stemtest.** Welke cloudaccounts zijn er (Azure via de school, ElevenLabs, Google Cloud)? Ik kan geen accounts aanmaken; ik heb per dienst een API-sleutel nodig, als omgevingsvariabele en nooit in git. Is er een budgetplafond? Heb je een voorkeur voor de stem (man/vrouw, Nederlands of Vlaams)? En mag ik een Piper-stemmodel downloaden (ca. 60 MB **[Giswerk]**)?
6. **Hardware.** Welke videokaart en schermresolutie hebben de pc's? Hebben ze allemaal een muis met klikbaar scrollwiel, en koptelefoons?
7. **Volgorde.** Jouw bouwfase 2 eindigt bij "eerste render en eerste animatie", maar animatie staat in leerfase 7, ná materialen en UV. Voorstel: een kort hoofdstuk *Eerste animatie* direct na de eerste render, en de diepte later in leerfase 7 (spiraal). Akkoord?
8. **Stappen zonder handeling.** Mag een puur uitlegmoment (zoals "welkom" of de terugblik) afgesloten worden met een knop *Verder*, of moet echt elke stap een handeling in Blender hebben?
9. **H02: eerst pijlen of eerst G?** Mijn voorstel is eerst de gekleurde verplaatspijlen: die zijn zichtbaar, klikbaar en hebben dezelfde kleuren als de assen uit H01. Daarna G als "de snelle manier", zoals in internettutorials. Of wil je meteen G?
10. **Naam en git.** Wat wordt de naam van het pakket ("Blenema4D" is nu alleen de mapnaam)? Ik heb hier een lokale git-repo aangemaakt; wil je later een remote (bijv. bij `mediavormgever-3D` op GitHub)?
