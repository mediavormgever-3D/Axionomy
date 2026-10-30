# 01 – Proof of concept: interface-onthulling

*Bouwfase 0, stap 0.3, 30-10-2026. Blender 5.2.3 LTS, Windows 11, RTX 5090, 2560×1351.*

Zekerheidslabels: **[Zeker]** = in deze PoC gemeten. **[Waarschijnlijk]** = volgt uit de meting of de broncode, niet los getest. **[Giswerk]** = niet getest.

## 1. Conclusie in vier regels

1. **Het kan met Python.** Blender start met alleen een lege viewport, het grid en onze leerpadbalk. Geen header, toolbar, sidebar, statusbalk, gizmo's of splash, en geen enkele actieve sneltoets (0 van 3228). **[Zeker]**
2. **Eén ding ontgrendelen werkt, en weer vergrendelen ook.** Na een klik op *Ontgrendel volgende stap* verschijnt de rode X-as en draait de middelste muisknop het beeld (74°). Daarna draait de middelste muisknop alleen nog; F3 en de rest blijven dicht. *Terug* zet alles weer dicht. **[Zeker]**
3. **Sluiproutes:** 26 sneltoetsen en 3 rechtsklikken veranderen niets; de screenshots zijn pixel voor pixel gelijk aan de beginstand. Eén restgat: rechtsklikken op een **knop** opent Blenders knop-contextmenu (§4). **[Zeker]**
4. **Geen C++ nodig** voor wat tot nu toe getest is. **[Zeker]** voor deze PoC, **[Waarschijnlijk]** voor de rest van Bouwfase 1.

## 2. Zelf proberen

```bat
poc\Start-PoC.bat
```

Dit start Blender zonder consolevenster (`blender-launcher.exe`), zonder adminrechten. Alleen `%APPDATA%\LeerpadPoC\` wordt beschreven, inclusief de tijdelijke bestanden. Weggooien = die map verwijderen.

Automatische test (er verschijnt ongeveer 40 seconden een Blender-venster; je eigen muis en toetsenbord worden in die modus genegeerd):

```powershell
powershell -ExecutionPolicy Bypass -File poc\tests\draai_poc_test.ps1
powershell -ExecutionPolicy Bypass -File poc\tests\vergelijk_schermafdrukken.ps1
```

## 3. Resultaten (laatste run: 56 geslaagd, 0 mislukt)

Volledig rapport: [`poc/rapport.json`](poc/rapport.json). Stabiliteit: sinds de reparatie van B2 (zie §4) acht runs zonder één mislukte controle. Tussen die runs heb ik alleen controles toegevoegd en B4 en B6 verbeterd.

| Onderdeel | Controle | Uitkomst |
|---|---|---|
| Isolatie | Gebruikersmap = eigen map; tijdelijke map (o.a. `quit.blend`) ook in de eigen map | ✔ |
| Beginbeeld | Eén venster, alleen een 3D-viewport; header, toolbar, sidebar, Tool Settings en HUD verborgen (eigenschap **én** gemeten grootte ≤ 1 px); statusbalk weg; geen gizmo's; grid aan; assen, cursor en tekst uit; scene leeg | ✔ |
| Voorkeuren | Niet opslaan, geen splash, geen opslagvraag; hoeken splitsen, randen verslepen en regio-pijltjes uit | ✔ |
| Leerpadbalk | Topbar vervangen; knop klikken ontgrendelt stap 1; de tekst ververst mee | ✔ |
| Sneltoetsen stap 0 | 0 van 3228 niet-modale keymap-items actief | ✔ |
| Sluiproutes stap 0 | F3, Spatie, Shift+A, Tab, N, T, Ctrl+Spatie, Ctrl+Alt+Spatie, Ctrl+, , F4, F9, Z, `, Q, Ctrl+N/O/S, F12, Numpad 1/5, Home, Ctrl+PgUp, Shift+F5, Ctrl+Z, F1, F2: niets veranderd | ✔ |
| Rechtsklik | In de viewport en op de balk (tekst): niets. Op een **knop**: contextmenu, zie §4 | ✔ / ⚠ |
| Middelste muisknop stap 0 | draait niet (0,0°) | ✔ |
| Stap 1 | Alleen `view3d.rotate` actief (middelste muisknop, touchpad-pan, muisrotatie); X-as zichtbaar, Y/Z niet; slepen draait 74°; F3 nog steeds dicht | ✔ |
| Terug naar stap 0 | Weer 0 sneltoetsen, middelste muisknop draait niet, X-as weg | ✔ |
| Ctrl+Q | Sluit Blender niet af | ✔ |
| Meetmethode | **Positieve controle:** F3 bewust open → zoekmenu verschijnt → screenshot verschilt (196.282 pixels). De pixelvergelijking ziet popups dus echt. | ✔ |
| Launcher | `blender-launcher.exe` geeft argumenten en omgevingsvariabelen door (53/53 via launcher) | ✔ |

Screenshots: [start](poc/01_start.png) · [stap 1 met X-as](poc/02_stap1_x_as.png) · [na draaien](poc/03_stap1_gedraaid.png) · [F3 in stap 0](poc/sluiproute_f3.png) · [controle: F3 bewust open](poc/controle_f3_bewust_open.png) · [rechtsklik op knop](poc/sluiproute_rmb_op_knop.png)

## 4. Bevindingen: wat de motor in Bouwfase 1 anders moet doen

| # | Bevinding | Gevolg voor de motor | Zekerheid |
|---|---|---|---|
| B1 | Interface aanpassen vanuit een timer **zonder venster in de context** laat Blender crashen (`WM_window_get_active_workspace`, nul-pointer). | Alle UI-wijzigingen via één functie die altijd `temp_override(window=…, screen=…)` gebruikt. | [Zeker] |
| B2 | Met `area` in de context verbergt Blender een regio **met een fade-animatie**. Komt er tijdens die animatie een tweede wijziging, dan zet Blender de regio weer **aan** (`screen_ops.cc:7415-7419`). Zichtbaar als: soms is de header er weer, soms niet. | Geen `area` in de override; alleen schrijven als de waarde echt verandert. | [Zeker] |
| B3 | Wijzigingen in de **gebruikers**-keymap gaan soms verloren als Blender die opnieuw opbouwt (Node Editor-items kwamen terug). | De whitelist past de **bron**-keymaps aan (actieve configuratie + add-ons) en roept daarna `keyconfigs.update()` aan. Audit op de gebruikers-keymap. | [Zeker] |
| B4 | De Topbar zit niet in `screen.areas`, dus `tag_redraw()` kan niet. | Verversen door `workspace.use_pin_scene` op zichzelf te zetten: dat stuurt een melding waar de Topbar naar luistert, zonder iets te wijzigen. | [Zeker] |
| B5 | **F3 doorzoekt álle menu's van de editor**, ook als de header met die menu's verborgen is (in de controle-screenshot: *Add → Armature, Camera, Curve…*). | F3 blijft dicht tot een late leerfase, **of** de motor vervangt de menu-`draw()`'s zodat F3 alleen ontgrendelde items vindt. Dat laatste test ik in Bouwfase 1. | [Zeker] de bevinding, [Waarschijnlijk] de oplossing |
| B6 | Blender schrijft `quit.blend` en crashlogs naar de algemene `%TEMP%`. | `Start.bat` zet `TEMP`/`TMP` naar `%APPDATA%\Leerpad\tmp`. Getest: werkt. | [Zeker] |
| B7 | **Rechtsklik op een knop** opent Blenders knop-contextmenu (C-code, geen keymap): *Add to Quick Favorites*, *Online Manual*, *Header ▸ Show Menus*. | Niet weg te krijgen met Python **[Waarschijnlijk]**. Het risico is klein: Quick Favorites (Q) staat dicht en wordt niet opgeslagen, *Show Menus* doet niets bij onze balk, en *Online Manual* opent alleen een webpagina. Voorstel: accepteren als restrisico. Studenten zien dit menu later toch bij elke Blender-knop. | [Zeker] dat het verschijnt |
| B8 | `view3d.rotate` vrijgeven geeft meteen alle manieren van draaien vrij: middelste muisknop, touchpad-pan en muisrotatie. | Goed voor touchpad-gebruikers (D-23): één ID per handeling, niet per apparaat. Of twee vingers op een Windows-touchpad echt `TRACKPADPAN` geeft, is niet getest. | [Zeker] / [Giswerk] |

## 5. Wat ik **niet** heb kunnen verifiëren

- **Echte invoer.** Alles is getest met gesimuleerde muis- en toetsenbordgebeurtenissen. Een echte muis, een echt touchpad en gebaren met twee vingers niet. → checklist hieronder.
- **Andere laptops:** andere schermresolutie, schaalinstelling (125 %, 150 %), videokaart en Windows-versie. De positie van de knop in de test is bij deze resolutie gemeten.
- Bestanden **slepen** naar het venster, **Alt+F4**, het kruisje van het venster, minimaliseren/maximaliseren, een tweede monitor.
- Sneltoetsen **tíjdens** het draaien (modale keymaps blijven bewust aan).
- Hoe het pakket zich gedraagt als de student via *Online Manual* (B7) de browser opent en terugkomt.
- De **Windows SmartScreen**-waarschuwing bij een gedownloade zip. De PoC draait hier vanuit een lokale map, dus die waarschuwing komt niet voor.

## 6. Checklist voor jou (ongeveer 10 minuten)

Start `poc\Start-PoC.bat`.

| # | Doe dit | Je hoort te zien |
|---|---|---|
| 1 | Kijk naar het beginscherm | Alleen een grijs grid en bovenin de balk *Leerpad · proof of concept*. Geen splash, geen menu's, geen knoppen in de viewport. |
| 2 | Sleep met de **middelste muisknop** in de viewport | Er gebeurt niets |
| 3 | Druk op F3, spatie, Shift+A, Tab, N, T, Ctrl+Spatie en een paar willekeurige toetsen | Er gebeurt niets |
| 4 | Rechtsklik in de viewport en op de balk (niet op een knop) | Er gebeurt niets |
| 5 | Probeer een rand of hoek van de viewport te verslepen | Er gebeurt niets |
| 6 | Klik **Ontgrendel volgende stap** | De balk toont *Stap 1*; er verschijnt een rode lijn (X-as) |
| 7 | Sleep met de middelste muisknop | Het beeld draait |
| 8 | Heb je een laptop? Probeer met **twee vingers** over het touchpad te bewegen | Draait het beeld? (Dat weet ik niet.) |
| 9 | Druk weer op F3, Shift+A, Tab | Er gebeurt nog steeds niets |
| 10 | Klik **Terug** en sleep met de middelste muisknop | De X-as is weg, draaien werkt niet meer |
| 11 | Rechtsklik op een knop van de balk | Klein menu met *Add to Quick Favorites / Online Manual / Header* (bekend, B7). Vind je dat acceptabel? |
| 12 | Sluit het venster met het kruisje | Blender sluit zonder vraag om op te slaan |

Laat me weten bij welk nummer iets anders gebeurt dan beschreven, liefst met een screenshot.
