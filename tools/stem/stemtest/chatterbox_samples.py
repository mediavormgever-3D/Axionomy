# SPDX-License-Identifier: GPL-3.0-or-later
"""Stemtest: Chatterbox Multilingual (lokaal, GPU). Draaien met tools/stem/.venv-chatterbox.

Twee varianten: de ingebouwde standaardstem en de Nederlandse referentiestem uit de demo
van Resemble. Die referentie is alleen voor deze test: het is de stem van een onbekend
persoon zonder duidelijke licentie.
"""

import json
import random
import time
import urllib.request

import numpy as np
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

from gemeenschappelijk import MODELLEN, UITVOER, bewaar, proefzinnen

REFERENTIE = MODELLEN / "chatterbox" / "nl_m.flac"
REFERENTIE_URL = "https://storage.googleapis.com/chatterbox-demo-samples/mtl_prompts/nl_m.flac"
INSTELLINGEN = {"language_id": "nl", "exaggeration": 0.5, "cfg_weight": 0.5, "temperature": 0.8}
ZAAD = 42


def zaai(n):
    random.seed(n)
    np.random.seed(n)
    torch.manual_seed(n)
    torch.cuda.manual_seed_all(n)


def genereer(model, tekst, referentie):
    zaai(ZAAD)
    kwargs = dict(INSTELLINGEN)
    if referentie:
        kwargs["audio_prompt_path"] = str(referentie)
    return model.generate(tekst, **kwargs).squeeze().cpu().numpy()


if not REFERENTIE.exists():
    REFERENTIE.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(REFERENTIE_URL, REFERENTIE)

laad_start = time.perf_counter()
model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
print(f"Model geladen in {time.perf_counter() - laad_start:.1f} s", flush=True)

for stem, referentie in (("standaardstem", None), ("demo-nl-referentie", REFERENTIE)):
    for zin_id, tekst in proefzinnen():
        start = time.perf_counter()
        audio = genereer(model, tekst, referentie)
        torch.cuda.synchronize()
        bewaar("chatterbox", stem, zin_id, audio, model.sr, tekst, time.perf_counter() - start,
               extra={"apparaat": "cuda", "instellingen": INSTELLINGEN, "zaad": ZAAD})

# Reproduceerbaarheid: geeft dezelfde zin met hetzelfde zaad exact hetzelfde geluid?
tekst = dict(proefzinnen())["s2"]
a = genereer(model, tekst, REFERENTIE)
b = genereer(model, tekst, REFERENTIE)
controle = {
    "zelfde_lengte": bool(len(a) == len(b)),
    "identiek": bool(len(a) == len(b) and np.array_equal(a, b)),
    "max_verschil": float(np.max(np.abs(a - b))) if len(a) == len(b) else None,
    "videogeheugen_piek_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2),
}
(UITVOER / "chatterbox" / "controle.json").write_text(json.dumps(controle, indent=2), encoding="utf-8")
print("Controle:", controle, flush=True)
