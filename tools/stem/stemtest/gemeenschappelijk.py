# SPDX-License-Identifier: GPL-3.0-or-later
"""Gedeelde hulpfuncties voor de stemtest (alleen ontwikkeltijd, niet in het pakket)."""

import json
from pathlib import Path

import numpy as np
import soundfile as sf

HIER = Path(__file__).resolve().parent
PROJECT = HIER.parents[2]
MODELLEN = HIER.parent / "modellen"
UITVOER = PROJECT / "docs" / "stemtest" / "audio"


def proefzinnen():
    """[(id, tekst), ...] uit proefzinnen.txt."""
    regels = (HIER / "proefzinnen.txt").read_text(encoding="utf-8").splitlines()
    return [tuple(r.split("\t", 1)) for r in regels if r.strip() and not r.startswith("#")]


def bewaar(engine, stem, zin_id, audio, samplerate, tekst, rekentijd_s, extra=None):
    """Schrijf één fragment als Ogg Vorbis (piek op -1 dBFS) en werk meta.json bij."""
    map_ = UITVOER / engine / stem
    map_.mkdir(parents=True, exist_ok=True)

    audio = np.asarray(audio, dtype=np.float32).squeeze()
    piek = float(np.max(np.abs(audio))) if audio.size else 0.0
    if piek > 0:
        audio = audio / piek * 0.89
    sf.write(map_ / f"{zin_id}.ogg", audio, samplerate, format="OGG", subtype="VORBIS")

    duur = len(audio) / samplerate
    meta_pad = map_ / "meta.json"
    meta = json.loads(meta_pad.read_text(encoding="utf-8")) if meta_pad.exists() else {}
    meta[zin_id] = {
        "tekst": tekst,
        "duur_s": round(duur, 2),
        "rekentijd_s": round(rekentijd_s, 2),
        "realtime_factor": round(rekentijd_s / duur, 3) if duur else None,
        "piek_voor_normalisatie": round(piek, 3),
        "samplerate": samplerate,
        **(extra or {}),
    }
    meta_pad.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{engine}/{stem}/{zin_id}: {duur:.1f} s audio in {rekentijd_s:.1f} s", flush=True)
