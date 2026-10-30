# DECISIONS

Elke ontwerpkeuze met reden. Status:
- **Genomen**: klein en omkeerbaar, binnen mijn opdracht.
- **Voorstel**: wacht op Kevin.
- **Kevin**: door Kevin besloten.

Zekerheidslabels: [Zeker] / [Waarschijnlijk] / [Giswerk].

---

### D-01 Projectroot is deze map; `source files/` blijft buiten git
**Status:** Genomen (30-10-2026)
**Keuze:** De repository is `Blenema4D/`, met de structuur uit de opdracht direct daaronder. De opdracht noemt de root `blender-leerpakket/`; die naam gebruiken we voor de zip die `bouw_pakket.py` maakt, tot er een definitieve naam is (vraag 10). `source files/` (1,9 GB) en `app/` (de Blender-binary) komen niet in git.
**Reden:** Je Blender-bron staat hier al. Een extra submap maakt alle paden een niveau dieper zonder voordeel. Binaries en de bronboom horen niet in een git-repo.
**Alternatief:** een submap `blender-leerpakket/`. Dat is later eenvoudig te verplaatsen.

### D-02 Officiële portable Blender 5.2.3 LTS, ongewijzigd; geen eigen build
**Status:** Voorstel (vraag 1)
**Keuze:** De officiële Windows x64-build van Blender **5.2.3 LTS**, ongewijzigd, in `app/blender/`. Die staat nu nog als `blender-5.2.3-windows-x64/` in de projectroot.
**Reden:** Dezelfde LTS-reeks als de bron die jij klaarzette (5.2.0), maar met de nieuwste bugfixes. De API-controles zijn op 5.2.3 zelf gedaan [Zeker, bronanalyse §3b]. Alles wat we nodig hebben, lijkt met Python te kunnen (bronanalyse §5) [Waarschijnlijk]. Op deze pc ontbreken compiler en bibliotheken [Zeker]. Een eigen build kost uren per build en onderhoud bij elke update, en bij een gewijzigde binary moet je ook de gewijzigde bron aanbieden (GPL).
**Gevolg:** de bronvermelding in het pakket verwijst naar de broncode van 5.2.3, niet naar de 5.2.0-map.
**Wanneer heroverwegen:** als de PoC een gat laat zien dat aantoonbaar niet met Python te dichten is. Dan stop ik en leg ik het aan je voor.

### D-03 Een app-template als drager, met een dunne schil naar `leerpad/`
**Status:** Voorstel (wordt getest in de PoC)
**Keuze:** Blender start met `--app-template <Pakketnaam>`. De template (`app_template/<Pakketnaam>/`) bevat `startup.blend` (lege scene en layouts), `userpref.blend` (keymap- en app-voorkeuren) en een `__init__.py` die het pakket `leerpad/` laadt.
**Reden:** Dit is het officiële Blender-mechanisme om een "eigen Blender" te maken: eigen startscene, eigen voorkeuren en speciale app-vlaggen (hoeken splitsen en randen verslepen uit) [Zeker, bronanalyse §4]. Een losse add-on kan geen eigen startup-bestand meenemen; met alleen `--python` mis je de voorkeuren.
**Afwijking van de richtlijn:** de extra map `app_template/`. Blender zoekt templates op een vaste plek (`<scripts>/startup/bl_app_templates_system/`); via `BLENDER_SYSTEM_SCRIPTS` wijzen we die plek aan in de pakketmap [Zeker].

### D-04 Isolatie via een eigen gebruikersmap per student
**Status:** Voorstel (locatie hangt af van vraag 3)
**Keuze:** `Start.bat` zet `BLENDER_USER_RESOURCES` naar een eigen map, bijvoorbeeld `%APPDATA%\<Pakketnaam>\blender`. De pakketmap is alleen-lezen. Voorkeuren worden nooit automatisch opgeslagen (`use_preferences_save = False`).
**Reden:** Zo blijft de normale Blender-installatie van de pc onaangeroerd, en andersom. Het werkt zonder admin en zonder registry. Studenten hebben waarschijnlijk geen schrijfrechten in een centraal uitgerolde map [Giswerk].

### D-05 De bovenbalk wordt de leerpadbalk
**Status:** Voorstel (vraag 2)
**Keuze:** We vervangen de inhoud van Blenders Topbar (`TOPBAR_HT_upper_bar.draw`) door onze eigen balk. Blenders menu's (File, Edit, ...) verschijnen daarin pas als een hoofdstuk ze ontgrendelt.
**Reden:** De Topbar is in een normaal hoofdvenster niet te verwijderen zonder C++ [Zeker, bronanalyse §5.2]. Echte Blender-knoppen klikken betrouwbaarder dan zelfgetekende knoppen met muisdetectie. Het leerpad krijgt zo een vaste, voorspelbare plek.
**Alternatief:** de modus *Toggle Fullscreen Area*. Die werkt alleen zolang er één editor is, dus maar tot ongeveer H09.

### D-06 Sneltoetsen: whitelist (alles dicht tenzij ontgrendeld)
**Status:** Genomen
**Keuze:** Bij elke wijziging in de ontgrendeling zet de motor `active` van elk niet-modaal keymap-item op uit, tenzij het op de whitelist staat. Modale keymaps (bijv. bevestigen/annuleren/asbeperking tíjdens G) blijven aan, omdat ze alleen werken binnen een operator die al toegestaan is.
**Reden:** Een blacklist mist altijd iets. Met een whitelist kan een automatische test bewijzen dat er niets openstaat wat niet open hoort. F3 en spatie (`wm.search_menu`) zitten standaard dicht.

### D-07 Detectie op toestand, niet op knoppen
**Status:** Genomen
**Keuze:** Een stap is klaar als een predicaat over de toestand waar is (de kubus staat ≥ 1 m verderop). De motor controleert met `bpy.app.timers` (5×/s) en `depsgraph_update_post`. `WindowManager.operators` is een extra signaal waar nodig.
**Reden:** Er bestaat geen algemene Python-hook "operator uitgevoerd" [Zeker], en `msgbus` meldt verplaatsen in de viewport niet [Zeker]. Toestand controleren werkt ongeacht de route (sneltoets, pijl, gereedschap) en overleeft Undo.

### D-08 UI-register met stabiele ID's
**Status:** Genomen
**Keuze:** Lessen verwijzen alleen naar ID's (`gizmo.verplaats`). `lessen/_ui_register.yaml` koppelt elke ID aan een van ongeveer tien mechanismen in de motor.
**Reden:** Zo kan een nieuw hoofdstuk zonder code. En als Blender bij een update iets hernoemt, hoeft het maar op één plek te worden aangepast.

### D-09 Lessen in YAML; PyYAML pure-Python meeleveren; eigen schemavalidator
**Status:** Genomen
**Keuze:** Auteurs schrijven YAML. Het pakket levert PyYAML in pure-Python-modus mee (MIT-licentie). De validator is eigen, kleine code, zonder `jsonschema`. `valideer_lessen.py` draait met de Python van Blender zelf.
**Reden:** YAML is prettiger te schrijven voor docenten dan JSON. Blender levert geen PyYAML mee [Zeker]. `jsonschema` heeft gecompileerde afhankelijkheden. Een docent die een hoofdstuk toevoegt, hoeft zo niets te installeren.

### D-10 Eén zin = één ondertitel = één audiobestand
**Status:** Genomen
**Keuze:** Ondertitel en stem synchroniseren per zin. De cache-sleutel is een hash van (engine + stem + lexiconversie + zin).
**Reden:** Dat is eenvoudig en robuust. Een gewijzigde zin raakt alleen zijn eigen bestand, en er is geen woordtiming van de TTS-dienst nodig.

### D-11 *Reset stap* via een momentopname bij het begin van de stap
**Status:** Voorstel (wordt getest in Bouwfase 1)
**Keuze:** Bij elke stapstart slaat de motor een kopie van de scene op in de tijdelijke map van de student. Reset laadt die terug zonder de UI te laden en past daarna de onthulling opnieuw toe.
**Reden:** Dit werkt voor elke toestand, ook voor een bewerkte mesh in latere hoofdstukken, zonder dat elke les zijn scene zelf hoeft te beschrijven.
**Risico:** laden kost tijd en kan handlers verstoren [Waarschijnlijk oplosbaar met `@persistent`]. Het alternatief is een declaratieve beginscene per stap.

### D-12 Voortgang: JSON met schemaversie, atomisch, met back-up
**Status:** Genomen
**Reden:** JSON is leesbaar voor jou en zit in de standaard-Python. Atomisch schrijven voorkomt een kapot bestand als de pc uitvalt. Met de schemaversie kunnen we later migreren.

### D-13 Licenties
**Status:** Voorstel
**Keuze:** De lesmotor (`leerpad/`, `tools/`, `app_template/`) wordt GPL-3.0-or-later. Voor lesteksten, audio en afbeeldingen kiest de school zelf (bijv. CC BY-SA 4.0). We leveren Blenders `license/` en `copyright.txt` mee, plus een `BRONNEN.md` met de bronvermelding. Het pakket krijgt een eigen naam en pictogram, niet het Blender-logo.
**Reden:** Code die `bpy` gebruikt, hoort GPL-compatibel te zijn [Waarschijnlijk]. Inhoud is geen code.

### D-14 Platformcode gescheiden, `pathlib` overal
**Status:** Genomen
**Keuze:** Alles wat Windows-specifiek is (`%APPDATA%`, gebruikersnaam, Verkenner openen), staat in `leerpad/platform/windows/`. De motor vraagt paden op via één functie.

### D-15 Twee namen voor "fase"
**Status:** Genomen
**Keuze:** *Bouwfase 0–4* voor de ontwikkeling, *Leerfase 1–11* voor het curriculum.
**Reden:** Je opdracht gebruikt "fase" voor beide; zo raken ze niet door elkaar.

### D-16 Didactische regels in het schema
**Status:** Genomen
**Keuze:** De validator dwingt af: hoogstens één `nieuw`-element per stap, tekst in de volgorde `waarom` → `hoe`, en per hoofdstuk een leerdoel, eindopdracht en terugblik.
**Reden:** Jouw principes uit §5 worden zo automatisch bewaakt, ook als later iemand anders hoofdstukken schrijft.

### D-17 Demo's in Python per hoofdstuk, met hulpfuncties, en ze ruimen zichzelf op
**Status:** Genomen
**Keuze:** `lessen/hXX/demo.py` gebruikt hulpfuncties uit `leerpad/engine/demo.py`. Alles wat een demo maakt, wordt na afloop verwijderd; de scene staat daarna weer op de beginstand van het hoofdstuk.
**Reden:** Je opdracht vraagt om `demo.py`. Met de hulpfuncties blijven demo's kort en consistent, en de student ziet nooit restanten van een demo.

### D-18 H01 en H02 met een tussenpoort
**Status:** Voorstel
**Keuze:** In Bouwfase 1 bouw ik eerst H01. Jij speelt het, en pas daarna bouw ik H02.
**Reden:** Zo volgt het werk zowel jouw regel "geen hoofdstuk N+1 vóór N is goedgekeurd" als jouw definition of done voor fase 1 (H01 en H02 samen).
