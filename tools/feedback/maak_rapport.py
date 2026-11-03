# SPDX-License-Identifier: GPL-3.0-or-later
"""Maak van de meetresultaten een pagina: elke render naast de feedback, plus tijden en geheugen.

    python -I -X utf8 tools/feedback/maak_rapport.py

Leest testresultaten/feedback/*.json en schrijft testresultaten/feedback/rapport.html (niet in git).
"""

import base64
import html
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2] / "testresultaten" / "feedback"
TIPS = json.loads((Path(__file__).parent / "tips.json").read_text(encoding="utf-8"))
TESTSET = json.loads((ROOT / "testset" / "testset.json").read_text(encoding="utf-8"))


def laad(naam):
    return json.loads((ROOT / f"{naam}.json").read_text(encoding="utf-8"))


# Mijn eigen lezing van het eerste antwoord per geval (variant Nederlands met scènefeiten).
SOORTEN = {"goed": "Bruikbaar", "zwak": "Klopt, zwakke tip", "deels": "Deels onwaar", "fout": "Misleidend"}
OORDEEL = {
    "robot-goed": ("zwak", "Oordeel klopt. De tip om het lijf te verplaatsen helpt niet verder."),
    "robot-grijs": ("goed", "Ziet dat kleur ontbreekt en wijst naar de juiste plek."),
    "robot-half": ("goed", "Noemt armen en benen, met een tip die de student kan doen."),
    "robot-los": ("fout", "Zegt dat alles goed is. De delen zweven los van elkaar."),
    "robot-kubus": ("goed", "Klopt en de tip past bij de beginner."),
    "robot-leeg": ("deels", "Prijst een basisvorm die er niet is: alleen de vloer staat er. De tip is wel goed."),
    "sneeuw-goed": ("fout", "Ziet neus en hoed, en zegt daarna dat ze ontbreken."),
    "sneeuw-half": ("deels", "Noemt twee bollen een cilinder. De tip om een bol toe te voegen is wel goed."),
    "sneeuw-anders": ("deels", "Herkent het huis. De tip noemt een Icosphere, die niet in de opdracht of de stof zit."),
    "materiaal-goed": ("fout", "Zegt dat er geen materialen zijn, terwijl goud, plastic en rubber er staan."),
    "materiaal-kleur": ("zwak", "Ziet dat het nog niet af is, maar de tip gaat over geel in plaats van over glans."),
    "materiaal-grijs": ("goed", "Klopt en wijst naar de Material-tab."),
    "huis-goed": ("zwak", "Oordeel klopt. Muren verplaatsen is geen zinvolle volgende stap."),
    "huis-half": ("goed", "Noemt deur en ramen, met een bruikbare tip."),
    "huis-anders": ("goed", "Herkent de robot en stuurt terug naar de opdracht."),
    "sfeer-goed": ("fout", "De lampen zijn warm en de sfeer klopt, toch vraagt het om warme lampen. De tip noemt ook de verkeerde tab."),
    "sfeer-fel": ("deels", "Verzint een rode lamp. De tip over een warme kleur is wel goed."),
    "textuur-goed": ("fout", "Ziet een houten kist op tegels en zegt daarna dat er geen textuur op zit."),
    "textuur-geen": ("zwak", "Ziet dat de textuur ontbreekt, maar de tip gaat over Base Color in plaats van Image Texture."),
    "schip-goed": ("zwak", "Oordeel klopt. De tip zegt weinig."),
}


def e(tekst):
    return html.escape(str(tekst))


def past_score(naam):
    d = laad(naam)
    verwacht = {g["id"]: g["verwacht"]["past"] for g in TESTSET}
    per = defaultdict(list)
    for a in d["antwoorden"]:
        per[a["id"]].append(a["antwoord"].get("past"))
    goed = sum(o == verwacht[i] for i, l in per.items() for o in l)
    totaal = sum(len(l) for l in per.values())
    wissel = sum(len(set(l)) > 1 for l in per.values())
    swap = sum({o, verwacht[i]} == {"ja", "nee"} for i, l in per.items() for o in l)
    return goed, totaal, swap, wissel, len(per)


def keuze_score(naam):
    d = laad(naam)
    per = defaultdict(list)
    for a in d["antwoorden"]:
        per[a["id"]].append(a["antwoord"].get("tip_nummer"))
    goed, kans, wissel = 0, 0.0, 0
    for i, keuzes in per.items():
        soort = i.split("-")[0]
        juist = TIPS[soort]["goed"][i]
        goed += sum(k in juist for k in keuzes)
        kans += len(keuzes) * len(juist) / len(TIPS[soort]["tips"])
        wissel += len(set(keuzes)) > 1
    return goed, sum(len(l) for l in per.values()), round(kans), wissel, len(per), per


def tijden(naam):
    d = laad(naam)
    eerste = [a for a in d["antwoorden"] if a["herhaling"] == 0]
    nieuw = [a["duur_s"] for a in eerste[1:]]
    return {"laad": d["laadtijd_s"], "eerste": eerste[0]["duur_s"], "min": min(nieuw), "max": max(nieuw), "med": median(nieuw),
            "ts": median(a["tokens_per_s"] for a in d["antwoorden"]), "piek": d["na_afloop"]["piek_mb"], "last": d.get("cpu_belasting_na_afloop")}


def getal(x):
    return f"{x:.1f}".replace(".", ",")


rijen_tijd = []
for naam, label, opm in [("cpu4", "CPU, 4 threads", ""), ("cpu8", "CPU, 8 threads", ""),
                         ("igpu", "Intel-iGPU", "Andere Blender-test liep mee"), ("gpu_feiten", "RTX 5090", "Geheugen op de kaart niet meegeteld"),
                         ("cpu4_keuze", "CPU, 4 threads, tip kiezen", "Korter antwoord")]:
    t = tijden(naam)
    spanne = f"{getal(t['min'])} tot {getal(t['max'])} s"
    rijen_tijd.append(f"<tr><th scope=row>{label}</th><td>{getal(t['laad'])} s</td><td>{getal(t['eerste'])} s</td><td>{spanne}</td>"
                      f"<td>{t['ts']:.0f}</td><td>{t['piek'] / 1024:.1f} GB".replace(".", ",") + f"</td><td class=opm>{opm}</td></tr>")

rijen_kwaliteit = []
for naam, label, opm in [("gpu_feiten", "Nederlands, met scènefeiten", "Beste van de vier, maar spreekt zichzelf tegen."),
                         ("gpu_zonder", "Nederlands, zonder scènefeiten", "Mist armen die er wel zijn."),
                         ("gpu_en", "Engels, met scènefeiten", "Antwoordt soms in het Nederlands.")]:
    g, n, s, w, c = past_score(naam)
    rijen_kwaliteit.append(f"<tr><th scope=row>{label}</th><td>{g} van {n}</td><td>{round(n / 3)}</td><td>{s}</td><td>{w if n > c else '-'}{' van ' + str(c) if n > c else ''}</td><td class=opm>{opm}</td></tr>")
kg, kn, kk, kw, kc, KEUZES = keuze_score("gpu_keuze")
rijen_kwaliteit.append(f"<tr><th scope=row>Kiezen uit tips die een mens schreef</th><td>{kg} van {kn}</td><td>{kk}</td><td>-</td><td>{kw} van {kc}</td><td class=opm>Niets verzonnen in de tip, wel vaak de verkeerde tip.</td></tr>")

telling = defaultdict(int)
for soort, _ in OORDEEL.values():
    telling[soort] += 1

eerste = {a["id"]: a["antwoord"] for a in laad("gpu_feiten")["antwoorden"] if a["herhaling"] == 0}
kaarten = []
for g in TESTSET:
    i = g["id"]
    a = eerste[i]
    soort, reden = OORDEEL[i]
    beeld = base64.b64encode((ROOT / "testset" / "klein" / f"{i}.jpg").read_bytes()).decode()
    ontbreekt = "; ".join(a.get("ontbreekt") or []) or "niets"
    lijst = KEUZES[i]
    tipset = TIPS[i.split("-")[0]]
    raak = sum(k in tipset["goed"][i] for k in lijst)
    tip_gekozen = tipset["tips"][max(set(lijst), key=lijst.count)]
    kaarten.append(f"""<article class="kaart s-{soort}">
<img src="data:image/jpeg;base64,{beeld}" alt="Render van testgeval {e(i)}" width=480 height=360 loading=lazy>
<div class=tekst>
<header><h3>{e(i)}</h3><span class="chip c-{soort}">{SOORTEN[soort]}</span></header>
<p class=opdracht>{e(g['opdracht'])}</p>
<dl>
<dt>Past volgens mij</dt><dd>{e(g['verwacht']['past'])}{' (' + e(g['uitleg']) + ')' if g['uitleg'] else ''}</dd>
<dt>Past volgens model</dt><dd>{e(a.get('past'))}</dd>
<dt>Model ziet</dt><dd>{e(a.get('wat_ik_zie'))}</dd>
<dt>Ontbreekt</dt><dd>{e(ontbreekt)}</dd>
<dt>Tip van model</dt><dd>{e(a.get('tip'))}</dd>
<dt>Gekozen tip</dt><dd>{e(tip_gekozen)} <span class=raak>{raak} van {len(lijst)} keer de juiste</span></dd>
</dl>
<p class=reden>{e(reden)}</p>
</div>
</article>""")

PAGINA = (Path(__file__).parent / "rapport_sjabloon.html").read_text(encoding="utf-8")
vulling = {"{{TIJD}}": "\n".join(rijen_tijd), "{{KWALITEIT}}": "\n".join(rijen_kwaliteit), "{{KAARTEN}}": "\n".join(kaarten),
           "{{GOED}}": str(telling["goed"]), "{{ZWAK}}": str(telling["zwak"]), "{{DEELS}}": str(telling["deels"]), "{{FOUT}}": str(telling["fout"]),
           "{{PAST}}": f"{past_score('gpu_feiten')[0]} van {past_score('gpu_feiten')[1]}", "{{KEUZE}}": f"{kg} van {kn}", "{{KANS}}": str(kk)}
for sleutel, waarde in vulling.items():
    PAGINA = PAGINA.replace(sleutel, waarde)
(ROOT / "rapport.html").write_text(PAGINA, encoding="utf-8")
print("rapport", round(len(PAGINA) / 1024), "KB", dict(telling), f"keuze {kg}/{kn} kans {kk}")
