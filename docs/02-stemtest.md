# 02 – Stemtest (lokaal, offline)

*Bouwfase 0, stap 0.4, 30-10-2026. Status: **samples klaar, jouw oordeel nodig**. Ik kan zelf niet luisteren; de keuze ligt bij jou.*

Zekerheidslabels: **[Zeker]** = gemeten of in het licentiebestand gelezen. **[Waarschijnlijk]** = afgeleid. **[Giswerk]** = niet getest.

## 1. Zo luister je

Open [`docs/stemtest/index.html`](stemtest/index.html) in je browser (dubbelklik). Per zin hoor je alle stemmen naast elkaar. **Blind luisteren** staat aan: namen verborgen, vaste geschudde volgorde (Stem A, B, …). Geef onderaan elke stem een cijfer van 1 tot 5 en klik *Kopieer mijn beoordeling*. Plak de tekst in de chat; daarin staat ook welke letter bij welke stem hoort.

Waar je op let:
- **Engelse termen in een Nederlandse zin**: *Edit Mode*, *Properties*, *Location*, *Shader Editor*, *Geometry Nodes*, *vertices*.
- **s2 tegenover s2b**: s2b is dezelfde zin met een uitspraakhint (*Eddit Mood*). Zo werkt het lexicon straks. Klinkt s2b beter, dan is het lexicon een goede oplossing voor die stem.
- **Toon**: warm en rustig, niet kinderachtig (s1, s6).
- **Een uur luisteren**: zou je dit een hele les aanhoren?

## 2. Opzet

- 9 proefzinnen ([`tools/stem/stemtest/proefzinnen.txt`](../tools/stem/stemtest/proefzinnen.txt)), voor alle stemmen dezelfde tekst.
- Alle fragmenten zijn genormaliseerd op dezelfde piek (−1 dBFS) en opgeslagen als Ogg Vorbis, het formaat dat het pakket straks ook gebruikt.
- **Blender kan deze bestanden lezen:** `aud.Sound(...)` in Blender 5.2.3 gaf 22.050 Hz, mono en de juiste lengte **[Zeker]**. Daadwerkelijk afspelen via de geluidskaart is nog niet getest.
- Alles draaide op deze pc (RTX 5090); er is niets naar een clouddienst gestuurd.
- **Bewust niet getest: XTTS-v2.** Om het te gebruiken moet je expliciet akkoord gaan met de Coqui-licentie (alleen niet-commercieel). Dat doe ik niet namens jou, en het was toch geen kandidaat.

## 3. Wat er getest is

| | Piper | Chatterbox Multilingual | Parkiet |
|---|---|---|---|
| Soort | klein neuraal model (VITS), per stem getraind | groot meertalig neuraal model, kan stemmen klonen | groot Nederlands neuraal model (Dia-architectuur, 1,6 miljard parameters), kan stemmen klonen |
| Getest | 5 stemmen: alex, pim, ronnie (NL), nathalie, rdh (BE) | ingebouwde standaardstem + Nederlandse demo-referentiestem | zonder referentie, vast zaad |
| Versie | piper-tts 1.8.0 | chatterbox-tts 0.1.7 | `pevers/parkiet` via transformers 5.2 |
| Draait op | CPU | GPU (CUDA) | GPU (CUDA) |
| Rekensnelheid (mediaan) | 13–26× sneller dan realtime, op de CPU **[Zeker]** | ± 1,5× sneller dan realtime; 3,5 GB videogeheugen; eerste zin ~30 s opwarmen **[Zeker]** | ± 2× **langzamer** dan realtime; 6,7 GB videogeheugen; model laden 70 s **[Zeker]** |
| Spreektempo | alex/rdh/nathalie 200–220 woorden/min, pim/ronnie 130–140; **instelbaar** (`length_scale`) | 170–175 woorden/min | 195 gemiddeld, maar sterk wisselend per zin (103–303) |
| Licentie model | **CC0** per stem (MODEL_CARD gelezen) **[Zeker]** | **MIT** **[Zeker]** | code MIT, gewichten **OpenRAIL-M** (gebruik toegestaan, met gedragsregels) **[Zeker]** dat dit de licentietag is |
| Herkomst | alex en rdh: volledig CC0. pim, ronnie, nathalie: verder getraind op een Engelse stem (lessac) met onduidelijkere licentie **[Waarschijnlijk]** | trainingsdata niet openbaar | trainingsdata niet openbaar |
| Zelfde tekst → zelfde geluid? | ja (deterministisch) **[Waarschijnlijk]** | vrijwel: maximaal verschil 0,00002 bij hetzelfde zaad **[Zeker]** | niet gemeten; met een vast zaad waarschijnlijk vergelijkbaar **[Giswerk]** |
| Bijzonderheden | uitspraak bij te sturen met fonemen of herspelling | onhoorbaar watermerk (PerTh) in elk fragment. Bij s8 brak het model een herhaling zelf af (`forcing EOS … token_repetition`) **[Zeker]**; de pipeline moet zulke fragmenten automatisch controleren | kiest zonder referentie zelf een stem; de maker waarschuwt voor "hallucinaties" bij onverwachte tekst |

### Uitschieters in duur (objectief signaal, geen oordeel)

Per zin heb ik de duur van elke stem vergeleken met de mediaan over alle stemmen ([`stemtest/afwijkingen.json`](stemtest/afwijkingen.json)). Twee echte uitschieters, waar je bij het luisteren extra op let:

- **Parkiet, s5:** 9,3 s tegen een mediaan van 5,8 s. Waarschijnlijk een lange pauze of extra klanken; Parkiet s2b is juist erg kort (2,4 s), dus mogelijk zijn daar woorden ingeslikt.
- **Chatterbox NL-demostem, s2:** 5,2 s tegen 3,5 s.

Piper pim en ronnie zijn bij álle zinnen langzamer. Dat is hun spreekstijl, geen fout.

## 4. Wat ik zonder luisteren al kan zeggen

1. **Licentie.** Alle drie mogen verspreid worden in een schoolpakket. Piper (alex, rdh) is het schoonst: CC0 van data tot model. Bij Chatterbox en Parkiet is de code vrij, maar is niet openbaar op welke data ze getraind zijn. **[Waarschijnlijk]**, geen juridisch advies.
2. **Eén consistente stem.** Piper heeft per stem altijd dezelfde stem. Chatterbox en Parkiet kunnen elke stem klonen uit een korte opname. Daarmee kan het pakket een **eigen stem** krijgen, maar dan moet die referentie wel van iemand komen die toestemming geeft. De demostem van Resemble heb ik alleen voor deze test gebruikt. Mogelijkheden voor later:
   - jij of een collega spreekt 20–30 seconden in, met toestemming: het pakket klinkt dan als "de docent";
   - een opname uit een CC0-dataset die juist voor spraaksynthese is ingesproken (bijv. de datasets achter Piper's ronnie en nathalie).
3. **Transparantie.** Vermeld in het pakket dat de stem met AI is gegenereerd. Dat is netjes, en sluit aan bij de transparantieregels van de Europese AI-verordening voor synthetische audio **[Waarschijnlijk]**. Het watermerk van Chatterbox helpt daar zelfs bij.
4. **Robuustheid.** Neurale modellen kunnen een woord herhalen, inslikken of afkappen; Chatterbox deed dat hier één keer bijna. De pipeline krijgt daarom per fragment een automatische controle: duur tegenover verwachte duur, plus eventueel spraakherkenning (§6).
5. **Praktisch.** De neurale modellen hebben een flinke GPU nodig, maar **alleen tijdens het maken** van de audio op deze pc. Studentenlaptops spelen alleen Ogg-bestanden af.

## 5. Voorlopig advies (vóór jouw luisteroordeel)

Op licentie, eenvoud en betrouwbaarheid wint **Piper (alex of rdh)**. Op natuurlijkheid verwacht ik dat **Chatterbox** of **Parkiet** wint, met een **eigen, toegestane referentiestem** **[Giswerk]**: ik kan het niet horen. Jouw cijfers beslissen. Daarna zet ik de gekozen engine in de echte pipeline (cache op hash, lexicon, automatische controle).

## 6. Optioneel: objectieve verstaanbaarheidscheck

Ik kan niet luisteren, maar een spraakherkenner wel. Met **Whisper** (open source, MIT; model ~1,5–3 GB van Hugging Face **[Giswerk]** wat de grootte betreft) laat ik elk fragment terugschrijven naar tekst en vergelijk ik dat met de bedoelde tekst. Dat geeft per stem een foutpercentage, en laat zien of bijvoorbeeld "Edit Mode" herkend wordt. Het vervangt jouw oor niet, maar vangt fouten zoals afgekapte zinnen automatisch af. Dit staat **niet** in de downloads die je al goedkeurde, dus ik vraag het apart.

## 7. Bestanden

- Samples: `docs/stemtest/audio/<engine>/<stem>/<zin>.ogg` + `meta.json` (duur, rekentijd, instellingen)
- Scripts: `tools/stem/stemtest/` (`piper_samples.py`, `chatterbox_samples.py`, `parkiet_samples.py`, `maak_luisterpagina.py`)
- Omgevingen en modellen (niet in git): `tools/stem/.venv-piper`, `tools/stem/.venv-chatterbox` (ook gebruikt voor Parkiet), `tools/stem/modellen/`
