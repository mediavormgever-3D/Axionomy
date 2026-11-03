# SPDX-License-Identifier: GPL-3.0-or-later
"""Train een eigen beslislaagje op de verborgen toestand van imajev en vergelijk dat met het meegeleverde laagje.

    python -I -X utf8 tools/feedback/train_laagje.py --model imajev-2b [--conditie gpu]

Stap 1 haalt per render en vraag de verborgen toestand op bij llama-server (bewaard, dus te hervatten).
Stap 2 past het laagje aan met alleen numpy: het meegeleverde laagje blijft het vertrekpunt en de trainset
mag er alleen zoveel van afwijken als de controlerenders aangeven. De 20 testscènes doen niet mee aan de training.
"""

import argparse
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy

sys.path.insert(0, str(Path(__file__).parent))
import meet_jev  # noqa: E402
from regels import kies_tip  # noqa: E402

meet_jev.POORT = 8794  # los van een meting die tegelijk loopt
ROOT = meet_jev.ROOT
VRAGEN = meet_jev.VRAGEN
TIPS = json.loads((Path(__file__).parent / "tips.json").read_text(encoding="utf-8"))
OPTIES = ["yes", "no", meet_jev.ONBEKEND]


def start(model, conditie, pooling="last"):
    map_ = ROOT / model
    uitvoer, opties = meet_jev.CONDITIES[conditie]
    logboek = open(ROOT / "server_train.log", "w", encoding="utf-8")
    server = subprocess.Popen([str(ROOT / uitvoer / "llama-server.exe"), "-m", str(map_ / f"{model}-Q4_K_M.gguf"), "--mmproj", str(map_ / f"{model}-mmproj-f16.gguf"),
                               "--host", "127.0.0.1", "--port", str(meet_jev.POORT), "-c", "4096", "-np", "1", "--embeddings", "--pooling", pooling, "-ub", "2048", *opties],
                              stdout=logboek, stderr=subprocess.STDOUT, creationflags=meet_jev.LAAG | meet_jev.GEEN_VENSTER)
    for _ in range(600):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{meet_jev.POORT}/health", timeout=2) as r:
                if r.status == 200:
                    break
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            pass
        time.sleep(0.5)
    with urllib.request.urlopen(f"http://127.0.0.1:{meet_jev.POORT}/props", timeout=10) as r:
        meet_jev.MARKER = json.load(r)["media_marker"]
    return server


def vector(pad, soort, nummer):
    prompt = meet_jev.rendered(meet_jev.tekst({}, VRAGEN[soort]["vragen"][nummer], OPTIES))
    beeld = base64.b64encode(pad.read_bytes()).decode()
    a = meet_jev.post("/embeddings", {"content": {"prompt_string": prompt, "multimodal_data": [beeld]}, "embd_normalize": -1})
    e = a[0]["embedding"]
    return numpy.array(e[-1] if isinstance(e[0], list) else e, dtype=numpy.float32)


def verzamel(model, conditie):
    """Geeft (X, meta); meta per rij: deel, render, soort, nummer, waar."""
    bestand = ROOT / f"vectoren_{model}.npz"
    klaar = {}
    if bestand.exists():
        d = numpy.load(bestand, allow_pickle=False)
        meta = json.loads(str(d["meta"]))
        klaar = {(m["deel"], m["render"], m["nummer"]): (m, x) for m, x in zip(meta, d["X"])}
    werk = []
    for g in json.loads((ROOT / "trainset" / "trainset.json").read_text(encoding="utf-8")):
        for nummer, w in enumerate(g["waar"]):
            if w is not None:
                werk.append(("train", g["id"], g["soort"], nummer, w, ROOT / "trainset" / g["render"]))
    for g in json.loads((ROOT / "testset" / "testset.json").read_text(encoding="utf-8")):
        soort = g["id"].split("-")[0]
        for nummer, w in enumerate(VRAGEN[soort]["waar"][g["id"]]):
            werk.append(("test", g["id"], soort, nummer, w, ROOT / "testset" / "jev" / g["render"]))
    te_doen = [w for w in werk if (w[0], w[1], w[3]) not in klaar]
    print(f"{len(werk)} vectoren nodig, {len(te_doen)} nog te doen", flush=True)
    if te_doen:
        server = start(model, conditie)
        begin = time.monotonic()

        def bewaar():
            rijen = list(klaar.values())
            numpy.savez(bestand, X=numpy.stack([x for _, x in rijen]), meta=json.dumps([m for m, _ in rijen]))

        try:
            for i, (deel, rid, soort, nummer, w, pad) in enumerate(te_doen):
                klaar[(deel, rid, nummer)] = ({"deel": deel, "render": rid, "soort": soort, "nummer": nummer, "waar": w}, vector(pad, soort, nummer))
                if i % 400 == 399:
                    bewaar()
                    print(f"  {i + 1}/{len(te_doen)} in {time.monotonic() - begin:.0f} s", flush=True)
            bewaar()
        finally:
            server.terminate()
    rijen = [klaar[(w[0], w[1], w[3])] for w in werk]
    return numpy.stack([x for _, x in rijen]), [m for m, _ in rijen]


def fit(X, y, startlogit, lam, stappen=25):
    """Newton op logloss + lam/2 |d|^2 met de bestaande logit als vaste start; de laatste kolom van X is de constante."""
    d = numpy.zeros(X.shape[1])
    straf = numpy.full(X.shape[1], lam)
    straf[-1] = 1e-6
    for _ in range(stappen):
        z = startlogit + X @ d
        p = 1 / (1 + numpy.exp(-z))
        gewicht = numpy.maximum(p * (1 - p), 1e-6)
        grad = X.T @ (p - y) + straf * d
        H = (X * gewicht[:, None]).T @ X + numpy.diag(straf)
        stap = numpy.linalg.solve(H, grad)
        d -= stap
        if numpy.abs(stap).max() < 1e-5:
            break
    return d


def logloss(y, z):
    z = numpy.clip(z, -30, 30)
    return float(numpy.mean(numpy.logaddexp(0, -z) * y + numpy.logaddexp(0, z) * (1 - y)))


def rangorde(y, z):
    pos, neg = z[y == 1], z[y == 0]
    if not len(pos) or not len(neg):
        return float("nan")
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))


def beoordeel(naam, meta_test, z):
    """Vragen, oordeel per scène en de tip die de regels eruit halen."""
    testset = {g["id"]: g for g in json.loads((ROOT / "testset" / "testset.json").read_text(encoding="utf-8"))}
    w = numpy.array([numpy.nan if m["waar"] is None else m["waar"] for m in meta_test])
    geldig = ~numpy.isnan(w)
    goed = int((((z > 0) == (w == 1)) & geldig).sum())
    per = {}
    for m, x in zip(meta_test, z):
        per.setdefault(m["render"], {})[m["nummer"]] = bool(x > 0)
    oordeel_goed, tip_goed, swap, fouten = 0, 0, 0, []
    for gid, antwoorden in per.items():
        soort = gid.split("-")[0]
        c = VRAGEN[soort]["criteria"]
        ja = sum(antwoorden[i] for i in range(c))
        oordeel = "ja" if ja == c else "nee" if ja == 0 else "deels"
        verwacht = testset[gid]["verwacht"]["past"]
        oordeel_goed += oordeel == verwacht
        swap += {oordeel, verwacht} == {"ja", "nee"}
        tip = kies_tip(soort, [antwoorden[i] for i in range(len(antwoorden))])
        if tip in TIPS[soort]["goed"][gid]:
            tip_goed += 1
        else:
            fouten.append(gid)
    uit = {"naam": naam, "vragen_goed": goed, "vragen": int(geldig.sum()), "rangorde": round(rangorde(w[geldig], z[geldig]), 3),
           "oordeel_goed": oordeel_goed, "tip_goed": tip_goed, "scenes": len(per), "verwisseld": swap, "tip_fout": fouten}
    print(f"{naam:34} vragen {goed}/{int(geldig.sum())}  rangorde {uit['rangorde']:.2f}  oordeel {oordeel_goed}/{len(per)}  tip {tip_goed}/{len(per)}  verkeerd: {','.join(fouten)}", flush=True)
    return uit


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="imajev-2b")
    p.add_argument("--conditie", default="gpu")
    args = p.parse_args()
    X, meta = verzamel(args.model, args.conditie)
    temperatuur = json.loads((ROOT / args.model / "calibration.json").read_text(encoding="utf-8"))["temperatures"]["choice:3-5"]
    W = meet_jev.lees_readout(ROOT / args.model / "decision_readout.safetensors")
    w0 = (W[0] - W[1]).astype(numpy.float64) / temperatuur
    is_train = numpy.array([m["deel"] == "train" for m in meta])
    X = X.astype(numpy.float64)
    schaal = X[is_train].std()
    F = numpy.hstack([X / schaal, numpy.ones((len(X), 1))])
    start_logit = X @ w0
    meta_test = [m for m in meta if m["deel"] == "test"]
    print(f"train {is_train.sum()} rijen, test {len(meta_test)} rijen, {X.shape[1]} getallen per rij", flush=True)
    resultaten = {"model": args.model, "train_rijen": int(is_train.sum()), "getallen": int(X.shape[1])}
    resultaten["meegeleverd"] = beoordeel("meegeleverd laagje", meta_test, start_logit[~is_train])

    # Kies de sterkte op 20% controlerenders, nooit op de testscènes.
    idx = numpy.where(is_train)[0]
    renders = sorted({meta[i]["render"] for i in idx})
    numpy.random.default_rng(7).shuffle(renders)
    controle = set(renders[: len(renders) // 5])
    is_controle = numpy.array([meta[i]["render"] in controle for i in idx])
    y = numpy.array([meta[i]["waar"] for i in idx], dtype=numpy.float64)
    Ft, st = F[idx], start_logit[idx]
    beste = None
    for lam in (1, 10, 100, 1000, 10000, 100000):
        d = fit(Ft[~is_controle], y[~is_controle], st[~is_controle], lam)
        fout = logloss(y[is_controle], st[is_controle] + Ft[is_controle] @ d)
        print(f"  sterkte {lam:>7}: controlefout {fout:.4f}, goed {float(((st[is_controle] + Ft[is_controle] @ d > 0) == (y[is_controle] == 1)).mean()):.3f}", flush=True)
        if beste is None or fout < beste[0]:
            beste = (fout, lam)
    lam = beste[1]
    d = fit(Ft, y, st, lam)
    z = start_logit[~is_train] + F[~is_train] @ d
    resultaten["eigen"] = beoordeel(f"eigen laagje (sterkte {lam})", meta_test, z)
    resultaten["sterkte"] = lam

    # Hoeveel voorbeelden zijn er nodig?
    rng = numpy.random.default_rng(11)
    resultaten["kleiner"] = []
    for deel in (0.03, 0.1, 0.3):
        kies = set(rng.permutation(renders)[: max(10, int(len(renders) * deel))].tolist())
        m = numpy.array([meta[i]["render"] in kies for i in idx])
        dd = fit(Ft[m], y[m], st[m], lam)
        r = beoordeel(f"eigen laagje, {len(kies)} renders", meta_test, start_logit[~is_train] + F[~is_train] @ dd)
        resultaten["kleiner"].append({"renders": len(kies), **r})

    # Werkt het laagje op een opdracht die het nooit zag?
    resultaten["onbekende_opdracht"] = {}
    for soort in VRAGEN:
        m = numpy.array([meta[i]["soort"] != soort for i in idx])
        dd = fit(Ft[m], y[m], st[m], lam)
        test_m = [i for i, x in enumerate(meta_test) if x["soort"] == soort and x["waar"] is not None]
        zz = (start_logit[~is_train] + F[~is_train] @ dd)[test_m]
        ww = numpy.array([meta_test[i]["waar"] for i in test_m])
        basis = start_logit[~is_train][test_m]
        volledig = z[test_m]
        resultaten["onbekende_opdracht"][soort] = {"zonder_training": int(((zz > 0) == (ww == 1)).sum()), "meegeleverd": int(((basis > 0) == (ww == 1)).sum()),
                                                  "met_training": int(((volledig > 0) == (ww == 1)).sum()), "vragen": len(test_m)}
        print(f"  {soort:10} meegeleverd {resultaten['onbekende_opdracht'][soort]['meegeleverd']}, zonder deze opdracht {resultaten['onbekende_opdracht'][soort]['zonder_training']}, "
              f"met deze opdracht {resultaten['onbekende_opdracht'][soort]['met_training']}, van {len(test_m)}", flush=True)

    numpy.save(ROOT / f"eigen_laagje_{args.model}.npy", numpy.concatenate([w0 + d[:-1] / schaal, d[-1:]]).astype(numpy.float32))
    (ROOT / f"training_{args.model}.json").write_text(json.dumps(resultaten, ensure_ascii=False, indent=1), encoding="utf-8")
    print("KLAAR", (ROOT / f"eigen_laagje_{args.model}.npy").stat().st_size, "bytes", flush=True)


if __name__ == "__main__":
    main()
