# 04 – Bouwfase 2: het fundament (H03 en verder)

*30-10-2026. Status: **gebouwd en automatisch getest**: H03–H28 (leerfasen 1–4). Jouw speelronde staat nog open (§5).*

Zekerheidslabels: **[Zeker]** = gemeten of getest. **[Waarschijnlijk]** = afgeleid. **[Giswerk]** = niet getest.

## 1. Hoofdstukken

| H | Titel | Nieuw (één per stap) | Eindopdracht |
|---|---|---|---|
| 03 | Standpunten | Navigation gizmo; Orthographic/Perspective als begrip | kubus in een zwevend spookvak, gecontroleerd in drie aanzichten |
| 04 | Draaien | R; R + as en graden als begrip | pijl naar een stip laten wijzen (twee draaiingen) |
| 05 | Schalen | S; S + as en factor als begrip | van een kubus een plank van 4 × 1 × 0,2 m maken |
| 06 | De Toolbar | Move, Rotate en Scale in de Toolbar | blok in een vak: verplaatsen én schalen |
| 07 | Het draaipunt | Origin als begrip; 3D Cursor; Pivot Point in de header | een deur laten scharnieren om zijn linkerrand |
| 08 | Wereld en lokaal | Transform Orientation (Global/Local) | een schuine plank 4 m in zijn eigen richting schuiven |
| 09 | Meer vormen | Add-menu (Shift+A); Shift+D; X/Delete | toren van minstens drie vormen tot 5 m |
| 10 | De Outliner | Outliner; hernoemen (dubbelklik); oogje als begrip | scene opruimen: hernoemen, verbergen, zichtbaar maken |
| 11 | Exacte getallen | Properties-editor (Object-tab, Transform) | drie objecten op exacte plek, schaal en draaiing |
| 12 | Ouders en kinderen | Shift-klik; Ctrl+P; Alt+P | zonnestelsel: maan ▸ planeet ▸ zon, en meedraaien |
| 13 | Groeperen | M (Move to Collection); oogje van een collection | **fase-project:** sneeuwpop in een collection |
| 14 | Waar bestaat een model uit? | Edit Mode (Tab, knoppen in de header); vertices, edges, faces als begrip | de vier bovenste vertices selecteren |
| 15 | Selecteren in Edit Mode | Select Mode (1/2/3); X-Ray (Alt+Z) | de onderkant selecteren door X-Ray heen |
| 16 | Vervormen | G, R, S in Edit Mode | piramide met een scherpe punt |
| 17 | Extruderen | E (ook met getal) | toren met een uitbouw |
| 18 | Loop cuts | Ctrl+R (scrollwiel voor meer) | raster van 3 × 3 op de voorkant |
| 19 | Insetten | I | diepe bak met dunne wanden |
| 20 | Bevelen | Ctrl+B (scrollwiel = segmenten); A | dobbelsteen met ronde randen |
| 21 | Normalen | Face Orientation (alleen in H21); Shift+N | cilinder rechtzetten |
| 22 | Modifiers | Modifier-tab; Subdivision Surface; Shade Smooth (rechtsklik) | zacht, plat kussen |
| 23 | Spiegelen | Mirror-modifier | **fase-project:** holle, gladde mok |
| 24 | Viewport Shading | vier shading-knoppen in de header | de verstopte kubus in een bol selecteren |
| 25 | De camera | camera-knopje bij de gizmo; Object Data-tab (Focal Length) | camera draaien tot de kubus in beeld is |
| 26 | Licht | Add ▸ Light (Point, Sun, Spot, Area) | warme avondsfeer |
| 27 | Eerste render | F12; Image ▸ Save As | eigen render maken en bewaren |
| 28 | Eerste animatie | Timeline; I (keyframe); spatie; Ctrl+F12 | stuiterbal als video |

Elk hoofdstuk heeft een demo, hints, een eindopdracht met voortgangskaart en een terugblik met herhaling en verdieping (Blender Manual 5.2; alle links gecontroleerd).

## 2. Hoe het getest is

| Test | Uitkomst |
|---|---|
| Validator (alle lessen) | in orde [Zeker] |
| Headless (`leerpad/tests/run.py`) | 22/22 [Zeker] |
| Scenario H01–H02 | 85/85 [Zeker] |
| Scenario H03–H05 | 36/36 [Zeker] |
| Scenario H06–H10 | 47/47 [Zeker] |
| Scenario H11–H13 | 34/34 [Zeker], ook vanuit de zip 0.2.0 |
| Scenario H14–H18 | 39/39 [Zeker] |
| Scenario H19–H23 | 35/35 [Zeker] |
| Scenario H24–H28 | H24–H26 32/32, H27–H28 17/17 (met echte render en MP4-video) [Zeker] |

De scenariotests spelen elk hoofdstuk van demo tot terugblik met gesimuleerde muis en toetsen, en controleren na stappen dat de sneltoetsen precies de whitelist zijn. Waar een klik niet betrouwbaar te simuleren is, zet de test de instelling direct; dat staat dan in de naam van de controle:
- Pivot Point en Transform Orientation kiezen in de header (dropdown).
- Een gereedschap kiezen in de Toolbar (`wm.tool_set_by_id`, hetzelfde als een klik).
- Hernoemen in de Outliner: gesimuleerde klikken worden in Blender nooit een dubbelklik, dus de test roept dezelfde operator aan. Dat de dubbelklik open staat, bewijst de audit.
- Getallen intypen in Properties (H11): de test zet de waarden direct; de velden zelf zijn gewone Blender-velden.
- Ctrl+P en Alt+P zijn met het echte menu getest; in de eindopdracht van H12 roept de test de Parent-operator aan, omdat Blender een menu op het laatst gekozen item opent.
- M ▸ New Collection (H13): de test gebruikt dezelfde operator met een naam.

## 3. Bevindingen

| # | Bevinding | Gevolg |
|---|---|---|
| F9 | Zonder de klasse `VIEW3D_HT_header` registreert Cycles niet (het hangt er een knop aan). [Zeker] | Alleen draw() vervangen (D-37). |
| F10 | Shift + rechtsklik op een leeg stuk grid zet de 3D Cursor niet op de vloer, maar op de oude kijkdiepte (een kegel kwam 2,7 m onder het grid). [Zeker] | Teksten: cursor op een object zetten (D-39). |
| F11 | Met Scale of Rotate actief tekent Blender de Move gizmo niet. Het actieve gereedschap blijft over hoofdstukken heen staan. [Zeker] | Elk hoofdstuk begint met Select Box (D-40). |
| F12 | Na een gebiedssplitsing kloppen de posities van de gebieden pas later; de Outliner kwam eerst links en te breed. [Zeker] | Het nieuwe gebied wordt herkend aan zijn pointer. |
| F13 | Blender opent een menu met het laatst gekozen item onder de muis. In het Add-menu kun je typen om te zoeken; dat zoekt alleen in ons gefilterde menu. [Zeker] | Geen sluiproute; de test zoekt door te typen. |
| F14 | De navigatie-gizmo werkt met dezelfde generieke gizmo-sneltoetsen als de Move gizmo. Een aanzicht via de gizmo wordt vanzelf Orthographic (*Auto Perspective*). [Zeker] | H03 gebruikt dat (D-34). |
| F15 | Doelvakken die in een object lagen, waren niet te zien. | Doelvakken worden bovenop getekend. |
| F16 | De panels van de Object-tab hebben geen `poll()`; een later toegevoegde wordt niet aangeroepen. [Zeker, rna_ui.cc] | Eenmalig opnieuw registreren met filter (D-41). |
| F17 | Bij een horizontale splitsing met factor ≤ 0,5 komt het nieuwe gebied onder. [Zeker, screen_edit.cc] | Properties komt direct onder de Outliner. |
| F18 | `move_to_collection` vraagt in 5.2 de ouder-collection als `collection_uid` (session-ID), niet als index. [Zeker] | Alleen relevant voor de tests. |

## 4. Bekende restrisico's (nieuw in deze bouwfase)

- **Rechtsklik op een veld of knop** opent Blenders eigen contextmenu (zoals D-26). Op de knoppen in de header en de Toolbar staan daarin o.a. *Online Manual* en *Add to Quick Favorites*. Vanaf de Properties (H11) komt daar ook *Insert Keyframe* bij; dat kan geen kwaad, maar maakt ongemerkt animatie. **[Waarschijnlijk]** niet met Python dicht te zetten.
- **Knoppen in de Outliner-regel** (het oogje) werken zodra de Outliner er is; dat hoort bij H10.

## 5. Speel-checklist (H03–H10)

1. H03: zie je de Navigation gizmo rechtsboven? Is het verschil Orthographic/Perspective duidelijk?
2. H04: is de eindopdracht (pijl naar de stip) te doen zonder hint?
3. H05: is het blauwe vak van de plank duidelijk?
4. H06: vind je Move, Rotate en Scale in de Toolbar? Werkt slepen?
5. H07: lukt het om de 3D Cursor op de rand van de deur te zetten? Is 0,15 m speling genoeg?
6. H08: wordt het verschil Global/Local duidelijk?
7. H09: werkt Shift+A, Shift+D en X zoals verwacht? Is de toren leuk?
8. H10: staat de Outliner goed rechts? Lukt hernoemen met een dubbelklik?
9. H11: is de Properties-editor rechtsonder duidelijk? Lukt intypen en slepen in de vakjes?
10. H12: is het verschil tussen geselecteerd en actief te zien? Werkt Ctrl+P ▸ Object?
11. H13: lukt M ▸ New Collection met een eigen naam? Is de sneeuwpop een leuk fase-project?
