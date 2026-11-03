# SPDX-License-Identifier: GPL-3.0-or-later
"""Vergelijk de antwoorden van het model met het antwoordmodel van de testset, en toon de tijden.

    python -I tools/feedback/analyseer.py gpu_feiten.json [--alles]
"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "testresultaten" / "feedback"
testset = {g["id"]: g for g in json.loads((ROOT / "testset" / "testset.json").read_text(encoding="utf-8"))}
TIPS = json.loads((Path(__file__).parent / "tips.json").read_text(encoding="utf-8"))
alles = "--alles" in sys.argv

for naam in [a for a in sys.argv[1:] if not a.startswith("--")]:
    d = json.loads((ROOT / naam).read_text(encoding="utf-8"))
    per = defaultdict(list)
    for a in d["antwoorden"]:
        per[a["id"]].append(a)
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
