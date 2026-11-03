# 05 – Bouwfase 3: het volledige traject (H29 en verder)

*30-10-2026. Status: **blok A gebouwd en automatisch getest**: H29–H33 (leerfase 5, materialen). Jouw speelronde staat nog open (§5). Gebouwd zonder tussenpoorten (D-28).*

Zekerheidslabels: **[Zeker]** = gemeten of getest. **[Waarschijnlijk]** = afgeleid. **[Giswerk]** = niet getest.

## 1. Hoofdstukken

| H | Titel | Nieuw (één per stap) | Eindopdracht |
|---|---|---|---|
| 29 | Wat is een materiaal | Material-tab (met New); Material Preview als begrip; Base Color | kubus, cilinder en vloer elk een eigen kleur |
| 30 | Glans en metaal | Roughness; Metallic | een gouden bol, en twee bollen in een eigen kleur |
| 31 | De Shader Editor | Shader Editor (kiezen, verslepen, rondkijken); verbinden door te slepen; Shift+A ▸ Emission | een bol die gloeit (Emission aan Surface, Strength ≥ 5) |
| 32 | Image Texture | Shift+A ▸ Image Texture; *Open* (bestandskiezer, al open sinds H27) | een tegelvloer met `tegels.png` |
| 33 | Procedurele textures | Shift+A ▸ Noise Texture; Shift+A ▸ Color Ramp | lava, marmer of een eigen patroon (Noise ▸ Color Ramp ▸ Base Color) |

Elk hoofdstuk heeft een demo, hints, een eindopdracht en een terugblik met herhaling en verdieping (Blender Manual 5.2).

**Nieuw in de motor**
- Material-tab met eigen panels: materiaalkeuze en *Surface* met alleen de ontgrendelde invoer (D-51); mechanisme `invoer`.
- Shader Editor onder de viewport, zonder header (D-57); gefilterd Add-menu (Shift+A) in de Shader Editor.
- Predicaten `materiaal`, `shader_invoer` (waarde, veranderd, gekoppeld), `kleuren_verschillend`, `node_bestaat`, `node_verbonden`, `node_geselecteerd`, `node_verplaatst`, `node_beeld_veranderd`, `kleurverloop_gekleurd`.
- Beginscene met `materiaal` per object; hoofdstukveld `weergave` (D-56); meshes met een UV-map.
- Textures per hoofdstuk naar *Afbeeldingen\Blenama4D\Textures*; *Open* begint daar (D-54). `tools/textures/maak_textures.py` maakt `hout.png` en `tegels.png`.
- Demo-hulpen `bol`, `materiaal`, `kleur`, `invoer`, `afbeelding`, `ruis`, `weergave`, en `decor`; demo's spelen op een leeg toneel (D-55).

**Ook gerepareerd (eerdere hoofdstukken)**
- H28: afspelen met de spatiebalk bleef op één frame staan; de whitelist zette ook Blenders timers uit (D-58).
- Een klik in de Outliner precies na een nieuwe scene (bijv. aan het eind van een demo) kon Blender laten crashen (D-59).
- H27: dubbelklikken, Esc en Enter in de bestandskiezer werkten niet, terwijl de hint om dubbelklikken vroeg (D-53).
- Scrollen in de Outliner en de Properties-editor (wiel en schuifbalk) was dicht (D-53).
- Demo's van H24–H28 stonden door de beginscene heen; Herhaal tijdens een demo liet demo-objecten staan (D-55).

## 2. Hoe het getest is

| Test | Uitkomst |
|---|---|
| Validator (alle lessen) | in orde: 33 hoofdstukken, 198 stappen, 65 UI-ID's [Zeker] |
| Headless (`leerpad/tests/run.py`) | 24/24, met nieuwe tests voor materialen en nodes en voor timer-items [Zeker] |
| Scenario H29–H33 | 65/65 [Zeker] |
| Volledige regressie H01–H33 (alle acht scenariotests, na D-58 en D-59) | 384/384: H01–H02 86, H03–H05 36, H06–H10 47, H11–H13 34, H14–H18 39, H19–H23 35, H24–H28 42 (nu met een controle dat afspelen echt loopt), H29–H33 65 [Zeker] |

Wat de scenariotest echt met muis en toetsenbord doet: een object aanklikken in de viewport en de Outliner, in de Shader Editor een node aanklikken en aan zijn kopregel verslepen, zoomen met het wiel, Home, een lijn bij *Surface* losslepen, verbinden door van socket naar socket te slepen (BSDF ▸ Surface, Emission ▸ Surface, Image Texture ▸ Base Color, Noise ▸ Base Color, Color Ramp ▸ Base Color) en nodes toevoegen met Shift+A en zoeken door te typen. Na stappen controleert de test dat de sneltoetsen precies de whitelist zijn, ook terwijl de bestandskiezer open staat.

Direct gezet (en zo genoemd in de controle):
- Een tab in de Properties-editor kiezen, en de knop New (de test roept `material.new` aan en zet het materiaal op het object).
- Kleuren en getallen in de Material-tab en in nodes (Base Color, Roughness, Metallic, Strength, Scale, de kleuren van de Color Ramp).
- Een bestand kiezen in de bestandskiezer: gesimuleerde klikken worden nooit een dubbelklik. De test controleert wel dat *Open* in de map Textures begint, en de audit dat dubbelklikken open staat.
- De plek van een net toegevoegde node (zodat de test de sockets kan vinden), en de lijn Noise ▸ Color Ramp (de hoogte van het kleurverloop in de node is niet gemeten).
- De eindopdracht van H33 bouwt de test via Python op.

## 3. Bevindingen

| # | Bevinding | Gevolg |
|---|---|---|
| F19 | Een nieuwe lijn die je in lege ruimte loslaat, opent een zoeklijst met álle passende nodes (*link-drag-search*). Die lijst komt niet uit `NODE_MT_add`. Een bestaande lijn losslepen opent hem niet. [Zeker, gemeten] | Restrisico, uitleg in de tekst van H31 (D-52). |
| F20 | *Open* in een Image Texture begint in `preferences.filepaths.texture_directory`. [Zeker, gemeten] | Textures-map in Afbeeldingen (D-54). |
| F21 | Node-coördinaten keer de UI-schaal zijn view-coördinaten; sockets liggen in rijen van 22 eenheden, de eerste 33 onder de bovenrand (Material Output: Surface op 59). Er is geen Python-API voor socketposities. [Zeker, gemeten] | Testhulp `node_plek`; echte sleeptests. |
| F22 | In Solid toont Blender de *Viewport Display*-kleur, niet de Base Color. [Zeker] | Hoofdstukveld `weergave` (D-56). |
| F23 | De hint van H27 vroeg om dubbelklikken in de bestandskiezer, maar de whitelist liet dat niet toe. [Zeker] | Bestandskiezer-sneltoetsen vanaf H27 (D-53). |
| F24 | Met links-klikken selecteren heeft `node.select` alleen een CLICK-variant, geen PRESS. Eén wieltik zoomt in een 2D-editor ongeveer 7,5%. [Zeker, gemeten] | Whitelist en drempel van H31 daarop aangepast. |
| F25 | Een afbeelding die in Python wordt gemaakt, heeft soort `UV_TEST`, niet `IMAGE`. [Zeker] | Opruimen spaart alleen Render Result en Viewer Node. |
| F26 | De whitelist zette ook Blenders timer-items uit. Afspelen in H28 bleef daardoor op één frame staan (48 → 48), terwijl Blender "speelt af" meldde; Home in de Shader Editor deed niets. [Zeker, gemeten met de oude whitelist] | Timer-items blijven altijd aan (D-58); de H28-test meet nu of de frames doorlopen. |
| F27 | Esc (annuleren) en Enter in de bestandskiezer staan in Blenders Screen-keymap, niet in die van de bestandskiezer. [Zeker] | Open met de bestandskiezer (D-53); de test sluit hem met een echte Esc. |
| F28 | Direct na het splitsen voor de Shader Editor klopt de maat van de viewport nog niet; een klik op een object kwam dan op de vloer terecht. [Zeker, gemeten] | Alleen de test wacht nu even; een student klikt nooit zo snel. |
| F29 | Een klik in de Outliner vlak nadat de motor de scene opnieuw had opgebouwd, liet Blender crashen: de Outliner-regel wees nog naar het weggegooide object. [Zeker, gemeten] | Na elke opbouw meteen tekenen (D-59). |

## 4. Bekende restrisico's (nieuw in dit blok)

- **Zoeklijst na een losgelaten lijn** (D-52): via die lijst kan een student elke node toevoegen. Niets gaat stuk, maar het is een sluiproute. Kevin beslist na de speeltest of de motor zulke nodes weghaalt.
- **De knoppen in een node** (bijv. de lijstjes *Linear* en *Flat* in een Image Texture, of *3D* en *fBM* in een Noise Texture) zijn gewone Blender-knoppen en dus allemaal te gebruiken. Ze veranderen alleen dat ene materiaal.
- **De Shader Editor volgt het actieve object.** Zonder actief object is hij leeg; de teksten zeggen steeds "klik eerst op ...".

## 5. Speel-checklist (H29–H33)

1. H29: vind je de Material-tab? Is het verschil Solid / Material Preview duidelijk? Werkt de kleurencirkel prettig?
2. H30: is het verschil tussen Roughness en Metallic zichtbaar in Material Preview? Is goud maken te doen zonder hint?
3. H31: is de Shader Editor groot genoeg op een laptopscherm? Lukt slepen van socket naar socket? Kom je de zoeklijst tegen, en is Esc dan duidelijk?
4. H32: opent *Open* echt in de map Textures? Lukt de dubbelklik op `hout.png`? Is de tegelvloer leuk?
5. H33: is de ketting Noise ▸ Color Ramp ▸ Base Color te volgen? Lukt het om de vlaggetjes van de Color Ramp te kiezen en te kleuren?
6. Algemeen: zijn de demo's nu rustiger, zonder dubbele objecten (ook H24–H28)?
7. Algemeen: de Timeline (sinds H28) toont in Blender 5.2 links een kolom met *Summary* en een zoekveld. Storend, of laten staan?

## 6. Blok B (H34–H37) en de regressie op zip 0.4.2

Blok B staat in de CHANGELOG (0.4.2). Volledige regressie **vanuit de uitgepakte zip 0.4.2**, alle tien scenariotests: **463/463** [Zeker]: H01–H02 86, H03–H05 36, H06–H10 47, H11–H13 34, H14–H18 39, H19–H23 35, H24–H28 42, H29–H33 66, H34–H37 43, Springen 35.

Eén foutmelding in de console tijdens H03–H05: een aanwijsdoos las een net weggegooid object. Geen crash en geen gevolg voor de student, wel een echte fout; gerepareerd in 0.5.0 [Zeker].

Nagemeten: Unwrap met de seams van H36 geeft twee rondjes en een rechthoek binnen de afbeelding (u 0–0,64, v 0–1). De tekst van H36 klopt [Zeker, headless gemeten].

## 7. Taalkeuze (D-63)

| Test | Uitkomst |
|---|---|
| Headless (`run.py`) | 30/30: elk hoofdstuk compleet vertaald, namen in scene en controles, interface [Zeker] |
| `gui_taal.py`, wisselen (start bij H01) | 46/46: echt menu, tijdens demo, H04 zonder namen (stap, scene en selectie blijven), H36 met namen (ook vanuit Edit Mode), echte klikken op Can en Blik, H10, H24, H37, kaart [Zeker] |
| `gui_taal.py`, herstart (start bij H36 in het Engels) | 8/8: taal onthouden, scene meteen vertaald [Zeker] |
| `gui_taal.py`, eerste start (geen naam) | 9/9: knop English met de muis in de naamvraag, naam typen, OK [Zeker] |
| Inspreeksite | Per taal opnemen via de echte `MediaRecorder` met een kunstmatig signaal: elke taal krijgt eigen index en opname, de andere taal blijft onaangeroerd, meeneembestand in het Engels [Zeker]. Een echte microfoon nog niet [Giswerk tot Kevin het probeert]. |

Beoordeeld op schermafdruk: leerpadbalk, ondertitels, menu Hoofdstukken met Engelse leerfasen, voortgangskaart en naamvraag. Geen Nederlandse resten gezien [Zeker]. De titel *Hoofdstukken* in de kop van het menu bestaat alleen als het menu via de test wordt geopend, niet via de knop in de balk [Waarschijnlijk].

De Engelse teksten zijn door mij vertaald en niet door een moedertaalspreker nagelezen [Giswerk of de toon overal goed is]. Termen zijn wel overal dezelfde. Kevin kan ze per hoofdstuk aanpassen in `teksten.en.yaml`; de validator bewaakt dat er niets ontbreekt.

"H01" blijft ook in het Engels H01, zodat een docent met twee talen in de klas hetzelfde nummer bedoelt.

## 8. Regressie op zip 0.5.0 en blok C (H38–H44)

**Regressie vanuit de uitgepakte zip 0.5.0:** twaalf van de dertien runs in één keer groen. H06–H10 faalde één keer op de gizmo-sleep in H08: de test wachtte 0,15 s op de lopende operator terwijl een andere meting de pc belastte. Opnieuw gedraaid vanuit de repo: 47/47; de test wacht nu tot 1,5 s [Waarschijnlijk dat het de drukte was: niet opnieuw vanuit de zip gedraaid, wel daarna vanuit de repo]. Totaal met die herhaling 526/526: H01–H02 86, H03–H05 36, H06–H10 47, H11–H13 34, H14–H18 39, H19–H23 35, H24–H28 42, H29–H33 66, H34–H37 43, Springen 35, Taal 46 + 8 + 9.

**Blok C:** scenariotest H38–H44 67/67 [Zeker]. Direct gezet, en zo genoemd in de test: velden in de Output-tab, Ctrl+P ▸ With Automatic Weights (keuze in een menu) en de knop Pose Mode.

| # | Bevinding | Gevolg |
|---|---|---|
| F30 | Alt+I vraagt in Blender 5.2 om bevestiging ("Delete keyframes from selected objects?"). [Zeker, schermafdruk] | De tekst van H39 zegt nu: klik op Delete. |
| F31 | In H43 zat de staart bijna helemaal achter het blok en draaide hij rond zijn eigen midden. [Zeker, schermafdruk] | Het blok beweegt nu dwars door beeld, de staart is zichtbaar en draait aan het blok (`oorsprong`). De opdracht is R, X, 45. |
| F32 | In H40 stond "de bovenste bal" terwijl Auto de linker bal is. [Zeker] | Tekst aangepast. |

## 9. Blok D (H45–H49)

Scenariotest H45–H49 68/68, headless 31/31, validator in orde: 49 hoofdstukken, 306 stappen, 93 UI-ID's [Zeker]. Echt met muis en toetsenbord: kwaststreken met slepen, Ctrl en Shift, F, Shift+spatie, V en G, Shift+A, Tab, G en E op een curve, Add Modifier met zoeken, oogjes en klikken in de Outliner. Direct gezet, en zo genoemd in de test: de knop Sculpt Mode, velden in de Properties-editor, het kruisje en Apply in de kop van een modifier, Shade Smooth en de knop Wireframe.

| # | Bevinding | Gevolg |
|---|---|---|
| F33 | Geen enkele kwaststreek deed iets: het filter hield `builtin.brush` tegen. [Zeker, gemeten] | D-64. |
| F34 | De asset shelf bedekte de ondertitel, en de object-pijlen stonden midden op de klei. [Zeker, schermafdruk] | Shelf dicht, pijlen uit in Sculpt Mode. |
| F35 | De kwastenlijst zit op **Shift**+spatie, want bij Blenders standaard is spatie afspelen. Mijn eerdere keymap-dump gaf spatie, omdat die een andere instelling gebruikte. De whitelist-audit ving dit. [Zeker] | Tekst en register aangepast. |
| F36 | Alleen de lijst met kwasten openen en sluiten is getest; een kwast met de muis kiezen uit de lijst niet. G en V zijn wel echt getest. [Giswerk of klikken in de lijst goed gaat tot iemand het probeert] | Speel-checklist. |

Speelpunten voor Kevin: voelt de standaard kwastgrootte goed op jullie schermen, en leest H46 duidelijk genoeg?

## 10. Blok E (H50–H52)

Scenariotest H50–H52 44/44, headless 31/31, validator in orde: 52 hoofdstukken, 334 stappen, 105 UI-ID's [Zeker]. Echt met muis en toetsenbord: Add Modifier met zoeken, Shift+A met zoeken, een node neerzetten op een lijn (Blender zet hem er dan tussen), Home. Direct gezet, en zo genoemd in de test: New in de modifier, getallen en keuzes in nodes, een bestand kiezen, en lijnen naar ingangen waarvan de hoogte in de node niet gemeten is.

| # | Bevinding | Gevolg |
|---|---|---|
| F37 | Een node die op een lijn valt, zet Blender ertussen. In H50 is dat precies wat we willen, in H52 kan het de normal map stukmaken. [Zeker, schermafdruk] | De hint van H52 noemt dit, met Ctrl+Z als uitweg. |
| F38 | Bij stenen als instances telt de overlay 205 objecten: elke instance telt mee. Dat is wat Blender laat zien, geen fout. [Zeker] | Geen. |

Restrisico: de lijnen naar de ingangen Instance, Height en Normal zijn in de test direct gelegd. Slepen naar zo'n ingang is in de Shader Editor wel getest (H31–H33), maar niet naar deze ingangen. [Waarschijnlijk dat het werkt.]

## 11. Blok F (H53–H56)

Scenariotest H53–H56 53/53, validator in orde: 56 hoofdstukken [Zeker]. De simulaties lopen echt: spatie, wachten op de frames, stoppen en terug met Shift+pijl links, en de uitkomst gemeten aan wat Blender tekent (de kubus landt op de vloer, het doek blijft op de bol hangen, de deeltjes vliegen weg, er is rook berekend). Direct gezet, en zo genoemd in de test: tabs en knoppen in de Properties-editor, velden daarin, en Quick Smoke en Quick Liquid.

| # | Bevinding | Gevolg |
|---|---|---|
| F39 | Liep de animatie nog bij een nieuwe scene, dan begon de simulatie halverwege en leek er niets te gebeuren. [Zeker, schermafdruk] | Een nieuwe scene stopt nu het afspelen. |
| F40 | De toren uit de eerste versie van H53 stond buiten beeld. [Zeker, schermafdruk] | Hij staat nu op de vloer. |
| F41 | Deeltjes vielen dwars door de vloer uit beeld, en met de standaard Scale (0,05) waren de druppels nauwelijks te zien. De oude test keek alleen naar het frame en meldde groen. [Zeker, gemeten en op schermafdruk] | De vloer heeft Collision, de tekst zet Scale op 1, en `deeltjes_ver` meet of ze echt wegvliegen. |
| F42 | Quick Smoke tekent de domain als draadmodel, dus rook is niet te zien in Material Preview en wel in Solid. Quick Liquid zet zelf de weergave op Wireframe. Mijn eerste tekst zei het andersom. [Zeker, gelezen in Blenders script en op schermafdruk] | Tekst aangepast. |
| F43 | Rondt een student een stap af terwijl de animatie loopt, dan begint de deeltjesberekening op dat moment opnieuw: even een tros rond de bol. Dat komt door de momentopname bij elke nieuwe stap. Na één keer doorlopen is het weer goed. [Waarschijnlijk de oorzaak; gezien op schermafdruk] | Laten staan: geen fout, wel een kort visueel hikje. |

Niet gemeten: hoe traag rook en water zijn op de laptops van studenten. Op deze pc liep het vlot, met daarnaast een andere meting. [Giswerk voor zwakkere laptops.] Daarom staat in de tekst dat traag normaal is.

## 12. Blok G (H57–H60)

Scenariotest H57–H60 64/64, headless groen, validator in orde: 60 hoofdstukken, 393 stappen [Zeker]. De test maakt echte renders in Eevee en Cycles, controleert dat die verschillen, laat Glare een zichtbaar ander beeld geven, knipt echte clips met K en X, en rendert echt een video met Ctrl+F12. Direct gezet, en zo genoemd in de test: keuzes en getallen in de Properties-editor en in nodes, bestanden kiezen en bewaren, en de export-vensters zelf.

| # | Bevinding | Gevolg |
|---|---|---|
| F44 | Blender 5 wil in de Video Editor een `sequencer_scene`, anders doet Add niets. [Zeker, gemeten] | D-68. |
| F45 | Een nieuwe clip hangt aan de muis tot je klikt. [Zeker, gemeten: `move_strips`] | Dat staat nu in de tekst van H59. |
| F46 | Het menu Add zit in de keymap `Sequencer`, niet in `SequencerCommon`. De whitelist-audit ving dit. [Zeker] | Register aangepast. |
| F47 | Standaard toont de Video Editor tijdcode en op elke clip het hele pad. [Zeker, schermafdruk] | Frames en alleen de naam. |

Niet gemeten: of klikken in het menu Export en dan in het export-venster goed gaat. Het menu en de operators zijn apart getest, maar gesimuleerde klikken in een bestandsvenster worden geen dubbelklik. [Waarschijnlijk dat het werkt; staat op de speel-checklist.]

Zo is de hele reeks nu gebouwd. Wat overblijft: een speelronde door een mens, de stem, en macOS.

## 13. Regressie op zip 1.0.0

Alle scenariotests vanuit de uitgepakte zip: H01–H02 86, H03–H05 36, H06–H10 47, H11–H13 34, H14–H18 39, H19–H23 35, H24–H28 42, H29–H33 66, H34–H37 43, H38–H44 67, H45–H49 68, H50–H52 44, creatieve opdracht 211, H53–H56 53, H57–H60 64, Springen 35, Taal 46 + 8 + 9. Totaal **1033/1033** [Zeker].
