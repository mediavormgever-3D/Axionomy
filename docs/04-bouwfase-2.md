# 04 – Bouwfase 2: het fundament (H03 en verder)

*30-10-2026. Status: **bezig**. Gebouwd en automatisch getest: H03–H10. Volgt: H11–H13 (blok C), H14–H23 (mesh), H24–H27b (kijken, licht, render, animatie).*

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

Elk hoofdstuk heeft een demo, hints, een eindopdracht met voortgangskaart en een terugblik met herhaling en verdieping (Blender Manual 5.2; alle links gecontroleerd).

## 2. Hoe het getest is

| Test | Uitkomst |
|---|---|
| Validator (alle lessen) | in orde [Zeker] |
| Headless (`leerpad/tests/run.py`) | 22/22 [Zeker] |
| Scenario H01–H02 | 85/85 [Zeker] |
| Scenario H03–H05 | 36/36 [Zeker] |
| Scenario H06–H10 | 43/43 [Zeker] |

De scenariotests spelen elk hoofdstuk van demo tot terugblik met gesimuleerde muis en toetsen, en controleren na stappen dat de sneltoetsen precies de whitelist zijn. Waar een klik niet betrouwbaar te simuleren is, zet de test de instelling direct; dat staat dan in de naam van de controle:
- Pivot Point en Transform Orientation kiezen in de header (dropdown).
- Een gereedschap kiezen in de Toolbar (`wm.tool_set_by_id`, hetzelfde als een klik).
- Hernoemen in de Outliner: gesimuleerde klikken worden in Blender nooit een dubbelklik, dus de test roept dezelfde operator aan. Dat de dubbelklik open staat, bewijst de audit.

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
