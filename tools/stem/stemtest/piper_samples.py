# SPDX-License-Identifier: GPL-3.0-or-later
"""Stemtest: Piper (lokaal, CPU). Draaien met tools/stem/.venv-piper."""

import time

import numpy as np
from piper import PiperVoice

from gemeenschappelijk import MODELLEN, bewaar, proefzinnen

# Alleen stemmen met een CC0-dataset (zie MODEL_CARD per stem).
STEMMEN = [
    "nl_NL-alex-medium",
    "nl_NL-pim-medium",
    "nl_NL-ronnie-medium",
    "nl_BE-nathalie-medium",
    "nl_BE-rdh-medium",
]

for stem in STEMMEN:
    voice = PiperVoice.load(MODELLEN / "piper" / f"{stem}.onnx")
    for zin_id, tekst in proefzinnen():
        start = time.perf_counter()
        stukken = list(voice.synthesize(tekst))
        audio = np.concatenate([s.audio_float_array for s in stukken])
        bewaar("piper", stem, zin_id, audio, stukken[0].sample_rate, tekst, time.perf_counter() - start,
               extra={"apparaat": "cpu"})
