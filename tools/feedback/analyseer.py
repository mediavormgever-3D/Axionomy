# SPDX-License-Identifier: GPL-3.0-or-later
"""Vergelijk de antwoorden van het model met het antwoordmodel van de testset, en toon de tijden.

    python -I tools/feedback/analyseer.py gpu_feiten.json [--alles]
"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from regels import kies_tip  # noqa: E402

ROOT = Path(__file__).resolve().parents[2] / "testresultaten" / "feedback"
testset = {g["id"]: g for g in json.loads((ROOT / "testset" / "testset.json").read_text(encoding="utf-8"))}
TIPS = json.loads((Path(__file__).parent / "tips.json").read_text(encoding="utf-8"))
VRAGEN = json.loads((Path(__file__).parent / "vragen.json").read_text(encoding="utf-8"))
alles = "--alles" in sys.argv


def analyseer_jev(naam, d):
    """Ja/nee per eis, de oordelen die daaruit volgen, en de gekozen tip."""
    print(f"\n=== {naam}: {d['model']} {d['conditie']} route {d['route']} variant {d['variant']} T={d['temperatuur']:.2f}, laadtijd {d.get('laadtijd_s')} s, geheugen {d.get('na_afloop')}")
    vraag_goed, vraag_totaal, altijd_ja, onbekend = 0, 0, 0, 0
    per_soort = defaultdict(lambda: [0, 0])
    ja_kans, nee_kans = [], []
    tip_rot, tip_rot_n, tip_samen, tip_n, wissel = 0, 0, 0, 0, 0
    past_goed, past_n, swap = 0, 0, 0
    regel_goed = 0
    per = defaultdict(list)
    for a in d["antwoorden"]:
        per[a["id"]].append(a)
    for gid, lijst in per.items():
        soort = gid.split("-")[0]
        waar = VRAGEN[soort]["waar"][gid]
        eisen_ja = 0
        for a in lijst:
            if a["soort"] != "vraag":
                continue
            k = a["kansen"]
            antwoord = k.index(max(k))
            if a["nummer"] < VRAGEN[soort]["criteria"] and k[0] > k[1]:
                eisen_ja += 1
            w = waar[a["nummer"]]
            if w is None:
                continue
            vraag_totaal += 1
            altijd_ja += w == 1
            onbekend += antwoord == 2
            raak = (k[0] > k[1]) == bool(w)
            vraag_goed += raak
            per_soort[soort][0] += raak
            per_soort[soort][1] += 1
            (ja_kans if w else nee_kans).append(k[0] / max(k[0] + k[1], 1e-9))
        c = VRAGEN[soort]["criteria"]
        oordeel = "ja" if eisen_ja == c else "nee" if eisen_ja == 0 else "deels"
        verwacht = testset[gid]["verwacht"]["past"]
        past_goed += oordeel == verwacht
        swap += {oordeel, verwacht} == {"ja", "nee"}
        past_n += 1
        t = next(a for a in lijst if a["soort"] == "tip")
        juist = TIPS[soort]["goed"][gid]
        regel = kies_tip(soort, [a["kansen"][0] > a["kansen"][1] for a in lijst if a["soort"] == "vraag"])
        regel_goed += regel in juist
        tip_rot += sum(k in juist for k in t["keuzes"])
        tip_rot_n += len(t["keuzes"])
        samen = t["kansen"].index(max(t["kansen"]))
        tip_samen += samen in juist
        tip_n += 1
        wissel += len(set(t["keuzes"])) > 1
        print(f"{gid:18} eisen ja {eisen_ja}/{c} oordeel {oordeel:5} (verwacht {verwacht:5}) tip {samen} regel {regel} goed {juist} {'OK' if regel in juist else 'FOUT'}")
    # Rangorde: hoe vaak krijgt een eis die er wel is een hogere ja-kans dan een eis die er niet is?
    paren = sum((j > n) + 0.5 * (j == n) for j in ja_kans for n in nee_kans)
    auc = paren / max(len(ja_kans) * len(nee_kans), 1)
    print(f"vragen goed {vraag_goed}/{vraag_totaal} (altijd ja: {altijd_ja}/{vraag_totaal}), onbekend {onbekend}, rangorde {auc:.2f}; per opdracht {dict(per_soort)}")
    print(f"oordeel uit eisen goed {past_goed}/{past_n}, ja-nee verwisseld {swap}")
    print(f"tip via regels goed {regel_goed}/{tip_n}; tip zelf gekozen goed {tip_samen}/{tip_n} samen, {tip_rot}/{tip_rot_n} per volgorde, wisselt {wissel}/{tip_n}")
    duren = sorted(d.get("per_beeld_s", {}).values())
    passen = sorted(x for a in d["antwoorden"] for x in a["passen_s"])
    if duren:
        print(f"per render {duren[0]} / {duren[len(duren) // 2]} / {duren[-1]} s (min/mediaan/max); per rekenstap mediaan {passen[len(passen) // 2]} s, {len(passen)} stappen")

for naam in [a for a in sys.argv[1:] if not a.startswith("--")]:
    d = json.loads((ROOT / naam).read_text(encoding="utf-8"))
    per = defaultdict(list)
    for a in d["antwoorden"]:
        per[a["id"]].append(a)
    if d.get("soort") == "jev":
        analyseer_jev(naam, d)
        continue
    if d["variant"] == "keuze":
        raak, totaal, wissel = 0, 0, 0
        print(f"\n=== {naam}: gekozen tip tegen de tip die een mens zou kiezen")
        for gid, lijst in per.items():
            soort = gid.split("-")[0]
            goed = TIPS[soort]["goed"][gid]
            keuzes = [a["antwoord"].get("tip_nummer") for a in lijst]
            raak += sum(k in goed for k in keuzes)
            totaal += len(keuzes)
            wissel += len(set(keuzes)) > 1
            print(f"{gid:18} goed {goed} kreeg {keuzes}  {'OK' if all(k in goed for k in keuzes) else 'FOUT'}  | {lijst[0]['antwoord'].get('wat_ik_zie', '')}")
        print(f"tip goed: {raak}/{totaal}; wisselt tussen herhalingen: {wissel}/{len(per)}")
        continue
    goed, buur, totaal, wissel = 0, 0, 0, 0
    verwarring = Counter()
    print(f"\n=== {naam}: conditie {d['conditie']}, variant {d['variant']}, laadtijd {d.get('laadtijd_s')} s, geheugen {d.get('na_afloop')}")
    for gid, lijst in per.items():
        verwacht = testset[gid]["verwacht"]["past"]
        oordelen = [a["antwoord"].get("past", "?") for a in lijst]
        if len(set(oordelen)) > 1:
            wissel += 1
        for o in oordelen:
            totaal += 1
            verwarring[(verwacht, o)] += 1
            goed += o == verwacht
            buur += {o, verwacht} != {"ja", "nee"}
        print(f"{gid:18} verwacht {verwacht:6} kreeg {'/'.join(oordelen)}")
        if alles:
            for a in lijst[:1]:
                print(json.dumps(a["antwoord"], ensure_ascii=False))
    duren = sorted(a["duur_s"] for a in d["antwoorden"])
    print(f"past goed: {goed}/{totaal}; ja-nee-verwisseling: {totaal - buur}; wisselt tussen herhalingen: {wissel}/{len(per)}")
    print("verwarring (verwacht, kreeg):", dict(sorted(verwarring.items())))
    print(f"duur: min {duren[0]}, mediaan {duren[len(duren) // 2]}, max {duren[-1]} s; tokens/s mediaan "
          f"{sorted(a['tokens_per_s'] for a in d['antwoorden'])[len(duren) // 2]}")
