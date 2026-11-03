# SPDX-License-Identifier: GPL-3.0-or-later
"""Eén rekenstap per render: een eigen laagje per vraag op het gemiddelde van de verborgen toestand.

    python -I -X utf8 tools/feedback/train_eenpass.py --model imajev-2b

imajev zelf heeft één rekenstap per vraag nodig; op een CPU telt dat op. Hier levert één stap een getallenreeks
voor de hele render, en per vraag beslist een klein getraind laagje. Het Engels speelt dan geen rol meer.
De 20 testscènes doen niet mee aan de training.
"""

import argparse
import base64
import json
import sys
import time
from pathlib import Path

import numpy

sys.path.insert(0, str(Path(__file__).parent))
import meet_jev  # noqa: E402
from regels import kies_tip  # noqa: E402
import train_laagje  # noqa: E402

ROOT = meet_jev.ROOT
VRAGEN = meet_jev.VRAGEN
TIPS = train_laagje.TIPS
PROMPT = "Inspect the image."


def verzamel(model, conditie, map_test, map_train):
    bestand = ROOT / f"eenpass_{model}{'_klein' if 'klein' in map_train else ''}.npz"
    train = json.loads((ROOT / "trainset" / "trainset.json").read_text(encoding="utf-8"))
    test = json.loads((ROOT / "testset" / "testset.json").read_text(encoding="utf-8"))
    werk = [(g["id"], ROOT / map_train / g["render"]) for g in train] + [(g["id"], ROOT / map_test / g["render"]) for g in test]
    if bestand.exists():
        d = numpy.load(bestand, allow_pickle=False)
        namen = json.loads(str(d["namen"]))
        if namen == [w[0] for w in werk]:
            return d["X"], train, test
    server = train_laagje.start(model, conditie, pooling="mean")
    begin = time.monotonic()
    X = []
    try:
        prompt = meet_jev.rendered(PROMPT)
        for i, (_, pad) in enumerate(werk):
            beeld = base64.b64encode(pad.read_bytes()).decode()
            a = meet_jev.post("/embeddings", {"content": {"prompt_string": prompt, "multimodal_data": [beeld]}, "embd_normalize": -1})
            e = a[0]["embedding"]
            X.append(numpy.array(e[-1] if isinstance(e[0], list) else e, dtype=numpy.float32))
            if i % 200 == 199:
                print(f"  {i + 1}/{len(werk)} in {time.monotonic() - begin:.0f} s", flush=True)
    finally:
        server.terminate()
    X = numpy.stack(X)
    numpy.savez(bestand, X=X, namen=json.dumps([w[0] for w in werk]))
    return X, train, test


def fit_vraag(F, y, lam):
    start = numpy.zeros(len(y))
    return train_laagje.fit(F, y, start, lam)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="imajev-2b")
    p.add_argument("--conditie", default="gpu")
    p.add_argument("--dim", type=int, default=128)
    p.add_argument("--map-test", default="testset/jev")
    p.add_argument("--map-train", default="trainset")
    args = p.parse_args()
    X, train, test = verzamel(args.model, args.conditie, args.map_test, args.map_train)
    n = len(train)
    gem = X[:n].mean(0)
    _, _, vt = numpy.linalg.svd(X[:n] - gem, full_matrices=False)
    basis = vt[: args.dim]
    Z = (X - gem) @ basis.T
    Z = Z / Z[:n].std(0)
    F = numpy.hstack([Z, numpy.ones((len(Z), 1))]).astype(numpy.float64)
    Ft, Fe = F[:n], F[n:]
    print(f"{n} trainrenders, {len(test)} testscènes, {X.shape[1]} getallen teruggebracht tot {args.dim}", flush=True)

    # Eén sterkte voor alle vragen, gekozen op 20% controlerenders.
    rng = numpy.random.default_rng(7)
    is_controle = rng.random(n) < 0.2
    beste = None
    for lam in (0.1, 1, 10, 100, 1000):
        fout, tel, raak = 0.0, 0, 0
        for soort, set_ in VRAGEN.items():
            rij = numpy.array([g["soort"] == soort for g in train])
            for nummer in range(len(set_["vragen"])):
                w = numpy.array([numpy.nan if not r or g["waar"][nummer] is None else g["waar"][nummer] for g, r in zip(train, rij)], dtype=numpy.float64)
                m = ~numpy.isnan(w)
                a, b = m & ~is_controle, m & is_controle
                if a.sum() < 10 or b.sum() < 2 or len(set(w[a])) < 2:
                    continue
                d = fit_vraag(Ft[a], w[a], lam)
                z = Ft[b] @ d
                fout += train_laagje.logloss(w[b], z) * b.sum()
                raak += int(((z > 0) == (w[b] == 1)).sum())
                tel += int(b.sum())
        print(f"  sterkte {lam:>6}: controlefout {fout / tel:.4f}, goed {raak}/{tel}", flush=True)
        if beste is None or fout / tel < beste[0]:
            beste = (fout / tel, lam)
    lam = beste[1]

    koppen = {}
    for soort, set_ in VRAGEN.items():
        rij = [g["soort"] == soort for g in train]
        for nummer in range(len(set_["vragen"])):
            w = numpy.array([numpy.nan if not r or g["waar"][nummer] is None else g["waar"][nummer] for g, r in zip(train, rij)], dtype=numpy.float64)
            m = ~numpy.isnan(w)
            koppen[(soort, nummer)] = fit_vraag(Ft[m], w[m], lam)

    goed, totaal, oordeel_goed, tip_goed, swap, fouten, per_soort = 0, 0, 0, 0, 0, [], {}
    regels_uit = []
    alle_y, alle_z = [], []
    for g, f in zip(test, Fe):
        soort = g["id"].split("-")[0]
        set_ = VRAGEN[soort]
        ja = []
        for nummer in range(len(set_["vragen"])):
            z = float(f @ koppen[(soort, nummer)])
            ja.append(z > 0)
            w = set_["waar"][g["id"]][nummer]
            if w is not None:
                totaal += 1
                goed += (z > 0) == bool(w)
                alle_y.append(w)
                alle_z.append(z)
                s = per_soort.setdefault(soort, [0, 0])
                s[0] += (z > 0) == bool(w)
                s[1] += 1
        c = set_["criteria"]
        k = sum(ja[:c])
        oordeel = "ja" if k == c else "nee" if k == 0 else "deels"
        oordeel_goed += oordeel == g["verwacht"]["past"]
        swap += {oordeel, g["verwacht"]["past"]} == {"ja", "nee"}
        tip = kies_tip(soort, ja)
        raak = tip in TIPS[soort]["goed"][g["id"]]
        tip_goed += raak
        if not raak:
            fouten.append(g["id"])
        regels_uit.append({"id": g["id"], "ja": ja, "oordeel": oordeel, "tip": tip})
    rang = train_laagje.rangorde(numpy.array(alle_y), numpy.array(alle_z))
    print(f"één rekenstap, sterkte {lam}: vragen {goed}/{totaal}  rangorde {rang:.2f}  oordeel {oordeel_goed}/{len(test)}  verwisseld {swap}  tip {tip_goed}/{len(test)}  verkeerd: {','.join(fouten)}", flush=True)
    print("per opdracht", per_soort, flush=True)
    grootte = (basis.size + gem.size + sum(v.size for v in koppen.values())) * 4
    uit = {"model": args.model, "dim": args.dim, "sterkte": lam, "vragen_goed": goed, "vragen": totaal, "rangorde": round(rang, 3), "oordeel_goed": oordeel_goed, "scenes": len(test),
           "verwisseld": swap, "tip_goed": tip_goed, "tip_fout": fouten, "per_opdracht": per_soort, "grootte_bytes": grootte, "antwoorden": regels_uit, "trainrenders": n}
    (ROOT / f"eenpass_{args.model}{'_klein' if 'klein' in args.map_train else ''}.json").write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
    print("KLAAR, laagjes samen", round(grootte / 1e6, 2), "MB", flush=True)


if __name__ == "__main__":
    main()
