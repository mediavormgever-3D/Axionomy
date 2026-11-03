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
import sys

sys.path.insert(0, str(Path(__file__).parent))
from regels import kies_tip  # noqa: E402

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


GRENS = 0.7
VRAGEN = json.loads((Path(__file__).parent / "vragen.json").read_text(encoding="utf-8"))
SCENEOPDRACHTEN = {"materiaal", "textuur"}  # in het product beslissen hier de controles op de scene


def jev_score(naam, met_scene=False):
    """(ja/nee goed, vragen, tip goed, tips per scène). Bij met_scene volgen materiaal en textuur uit de scene zelf."""
    per = defaultdict(dict)
    for a in laad(naam)["antwoorden"]:
        if a["soort"] == "vraag":
            per[a["id"]][a["nummer"]] = a["kansen"]
    goed, vragen, tip_goed, tips = 0, 0, 0, {}
    for gid, antwoorden in per.items():
        soort = gid.split("-")[0]
        ja = []
        for i in range(len(antwoorden)):
            k = antwoorden[i]
            j = k[1] / max(k[0] + k[1], 1e-9) < GRENS
            w = VRAGEN[soort]["waar"][gid][i]
            if w is not None:
                vragen += 1
                goed += j == bool(w)
            ja.append(bool(w) if met_scene and soort in SCENEOPDRACHTEN and w is not None else j)
        tips[gid] = kies_tip(soort, ja)
        tip_goed += tips[gid] in TIPS[soort]["goed"][gid]
    return goed, vragen, tip_goed, tips


kg, kn, kk, kw, kc, KEUZES = keuze_score("gpu_keuze")
g_past, g_n, _, _, _ = past_score("gpu_feiten")
r2 = jev_score("jev_2b_lm_beeld")
r4 = jev_score("jev_4b_lm_beeld")
echt = jev_score("jev_2b_echt_480")
echt_scene = jev_score("jev_2b_echt_480", met_scene=True)
eenpass_groot = json.loads((ROOT / "eenpass_imajev-2b_groot.json").read_text(encoding="utf-8"))
eenpass_klein = json.loads((ROOT / "eenpass_imajev-2b_klein.json").read_text(encoding="utf-8"))
eenpass_echt = json.loads((ROOT / "eenpass_imajev-2b_viewport.json").read_text(encoding="utf-8"))
klein = jev_score("jev_2b_lm_klein")
rijen_route = [
    f"<tr><th scope=row>Gemma 4 E2B schrijft zelf</th><td>{g_past} van {g_n} (past het)</td><td>-</td><td>tekst</td><td>3,4 GB</td><td class=opm>Onware zinnen, die je vooraf niet kunt nakijken</td></tr>",
    f"<tr><th scope=row>Gemma 4 E2B kiest uit tips</th><td>-</td><td>{kg} van {kn}</td><td>tekst</td><td>3,4 GB</td><td class=opm>Niets verzonnen, wel vaak de verkeerde tip</td></tr>",
    f"<tr><th scope=row>imajev 2B op renders</th><td>{r2[0]} van {r2[1]}</td><td>{r2[2]} van 20</td><td>één per vraag</td><td>1,9 GB</td><td class=opm>Beeld van 720 x 540 uit Eevee</td></tr>",
    f"<tr><th scope=row>imajev 4B op renders</th><td>{r4[0]} van {r4[1]}</td><td>{r4[2]} van 20</td><td>één per vraag</td><td>3,4 GB</td><td class=opm>Niet beter, wel bijna twee keer zo groot</td></tr>",
    f"<tr><th scope=row>imajev 2B op kleine renders</th><td>{klein[0]} van {klein[1]}</td><td>{klein[2]} van 20</td><td>één per vraag</td><td>1,9 GB</td><td class=opm>Beeld van 480 x 360 uit Eevee</td></tr>",
    f"<tr><th scope=row>Eigen laagjes op kleine renders</th><td>{eenpass_klein['vragen_goed']} van {eenpass_klein['vragen']}</td><td>{eenpass_klein['tip_goed']} van 20</td><td>één per render</td><td>1,9 GB + 1 MB</td><td class=opm>Zelf getraind op 930 renders uit Blender</td></tr>",
    f"<tr><th scope=row>Eigen laagjes, echte route</th><td>{eenpass_echt['vragen_goed']} van {eenpass_echt['vragen']}</td><td>{eenpass_echt['tip_goed']} van 20</td><td>één per render</td><td>1,9 GB + 1 MB</td><td class=opm>Getraind op Eevee, getest op viewport-beelden: dat scheelt veel</td></tr>",
    f"<tr><th scope=row>imajev 2B, echte route</th><td>{echt[0]} van {echt[1]}</td><td>{echt[2]} van 20</td><td>één per vraag</td><td>1,9 GB</td><td class=opm>Viewport-beeld van 480 x 360 in Blender</td></tr>",
    f"<tr class=keuze><th scope=row>Echte route met scenecontroles</th><td>-</td><td>{echt_scene[2]} van 20</td><td>hoogstens één per vraag</td><td>1,9 GB</td><td class=opm>Materiaal en textuur controleert de scene (berekend)</td></tr>",
]


def tijd_uit(naam):
    d = laad(naam)
    eerste = [a for a in d["antwoorden"] if a["herhaling"] == 0][1:]
    return median(a["duur_s"] for a in eerste), d["na_afloop"]["piek_mb"] / 1024


cpu = json.loads((ROOT / "eenpass_cpu_imajev-2b_cpu4.json").read_text(encoding="utf-8"))
gem4, gem4_p = tijd_uit("cpu4")
gem8, gem8_p = tijd_uit("cpu8")
gemi, gemi_p = tijd_uit("igpu")
gemg, gemg_p = tijd_uit("gpu_feiten")
vier = laad("jev_4b_cpu4")
rijen_tijd = [
    f"<tr class=keuze><th scope=row>imajev 2B, CPU 4 threads, 480 x 360</th><td>{getal(cpu['jev_klein']['mediaan'])} s per vraag</td><td>{getal(cpu['na_afloop']['piek_mb'] / 1024)} GB</td><td class=opm>De instelling in het product</td></tr>",
    f"<tr><th scope=row>imajev 2B, CPU 4 threads, 720 x 540</th><td>{getal(cpu['jev']['mediaan'])} s per vraag</td><td>{getal(laad('jev_2b_cpu4')['na_afloop']['piek_mb'] / 1024)} GB</td><td class=opm></td></tr>",
    f"<tr><th scope=row>imajev 4B, CPU 4 threads, 720 x 540</th><td>{getal(sorted(x for a in vier['antwoorden'] for x in a['passen_s'])[12])} s per vraag</td><td>niet gemeten</td><td class=opm>Reeks na één scène afgebroken door een verbindingsfout</td></tr>",
    f"<tr><th scope=row>Gemma 4 E2B, CPU 4 threads</th><td>{getal(gem4)} s per tekst</td><td>{getal(gem4_p)} GB</td><td class=opm></td></tr>",
    f"<tr><th scope=row>Gemma 4 E2B, CPU 8 threads</th><td>{getal(gem8)} s per tekst</td><td>{getal(gem8_p)} GB</td><td class=opm></td></tr>",
    f"<tr><th scope=row>Gemma 4 E2B, Intel-iGPU</th><td>{getal(gemi)} s per tekst</td><td>{getal(gemi_p)} GB</td><td class=opm>Niet sneller dan de CPU; een andere Blender-test liep mee</td></tr>",
    f"<tr><th scope=row>Gemma 4 E2B, RTX 5090</th><td>{getal(gemg)} s per tekst</td><td>{getal(gemg_p)} GB</td><td class=opm>Geheugen op de kaart niet meegeteld</td></tr>",
]
rijen_training = [f"<tr><th scope=row>{naam}</th><td>{e_['vragen_goed']} van {e_['vragen']}</td><td>{e_['tip_goed']} van 20</td><td>{getal(e_['grootte_bytes'] / 1e6)} MB</td><td>{opm}</td></tr>"
                  for naam, e_, opm in [("Renders 720 x 540", eenpass_groot, "5,5 s op de CPU"), ("Renders 480 x 360", eenpass_klein, "2,35 s op de CPU"),
                                        ("Viewport 480 x 360", eenpass_echt, "De echte route: niet beter dan imajev zelf")]]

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
    tipset = TIPS[i.split("-")[0]]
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
<dt>imajev 2B</dt><dd>{e(tipset["tips"][echt[3][i]])} <span class=chip style="font-weight:400">{'juiste tip' if echt[3][i] in tipset["goed"][i] else 'niet de juiste tip'}</span></dd>
</dl>
<p class=reden>{e(reden)}</p>
</div>
</article>""")

PAGINA = (Path(__file__).parent / "rapport_sjabloon.html").read_text(encoding="utf-8")
vulling = {"{{TIJD}}": "\n".join(rijen_tijd), "{{ROUTES}}": "\n".join(rijen_route), "{{TRAINING}}": "\n".join(rijen_training), "{{KAARTEN}}": "\n".join(kaarten),
           "{{GOED}}": str(telling["goed"]), "{{ZWAK}}": str(telling["zwak"]), "{{DEELS}}": str(telling["deels"]), "{{FOUT}}": str(telling["fout"]),
           "{{KANS}}": str(kk), "{{ECHT_TIP}}": str(echt[2]), "{{SCENE_TIP}}": str(echt_scene[2]), "{{CPU_KLEIN}}": getal(cpu["jev_klein"]["mediaan"]),
           "{{ALTIJD_JA}}": str(sum(w == 1 for s in VRAGEN.values() for rij in s["waar"].values() for w in rij))}
for sleutel, waarde in vulling.items():
    PAGINA = PAGINA.replace(sleutel, waarde)
(ROOT / "rapport.html").write_text(PAGINA, encoding="utf-8")
print("rapport", round(len(PAGINA) / 1024), "KB", dict(telling), f"keuze {kg}/{kn} kans {kk}; echt {echt[:3]}; met scene {echt_scene[2]}; 2b {r2[:3]}; 4b {r4[:3]}")
