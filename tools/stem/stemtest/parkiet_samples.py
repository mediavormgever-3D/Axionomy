# SPDX-License-Identifier: GPL-3.0-or-later
"""Stemtest: Parkiet (Nederlands Dia-model, lokaal, GPU). Draaien met tools/stem/.venv-chatterbox
(die heeft al transformers 5.2 en PyTorch met CUDA 12.8).

Zonder referentie-opname kiest Dia bij elke generatie zelf een stem; daarom staat het zaad vast.
"""

import random
import time

import numpy as np
import torch
from transformers import AutoProcessor, DiaForConditionalGeneration

from gemeenschappelijk import bewaar, proefzinnen

MODEL = "pevers/parkiet"
# Instellingen uit src/parkiet/dia/inference_hf.py; max_new_tokens verlaagd (≈ 12 s audio).
INSTELLINGEN = {"max_new_tokens": 1024, "guidance_scale": 3.0, "temperature": 1.8, "top_p": 0.90, "top_k": 50}
ZAAD = 42


def zaai(n):
    random.seed(n)
    np.random.seed(n)
    torch.manual_seed(n)
    torch.cuda.manual_seed_all(n)


def voorbereid(tekst):
    """Aanwijzingen van Parkiet: kleine letters, getallen als woorden, beginnen met [S1]."""
    return "[S1] " + tekst.lower().replace("3d", "drie-d")


laad_start = time.perf_counter()
processor = AutoProcessor.from_pretrained(MODEL)
model = DiaForConditionalGeneration.from_pretrained(MODEL).to("cuda")
samplerate = processor.feature_extractor.sampling_rate
print(f"Model geladen in {time.perf_counter() - laad_start:.1f} s, samplerate {samplerate}", flush=True)

for zin_id, tekst in proefzinnen():
    zaai(ZAAD)
    invoer = voorbereid(tekst)
    inputs = processor(text=[invoer], padding=True, return_tensors="pt").to("cuda")
    start = time.perf_counter()
    uit = model.generate(**inputs, **INSTELLINGEN)
    audio = processor.batch_decode(uit)[0]
    torch.cuda.synchronize()
    audio = audio.float().cpu().numpy() if hasattr(audio, "cpu") else np.asarray(audio, dtype=np.float32)
    bewaar("parkiet", "zonder-referentie", zin_id, audio, samplerate, tekst, time.perf_counter() - start,
           extra={"apparaat": "cuda", "invoer_model": invoer, "instellingen": INSTELLINGEN, "zaad": ZAAD,
                  "videogeheugen_piek_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2)})
