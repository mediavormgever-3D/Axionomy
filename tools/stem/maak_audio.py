# SPDX-License-Identifier: GPL-3.0-or-later
"""Stem-pipeline (PLAN §2.10, D-10): teksten.nl.yaml → lexicon → TTS → één Ogg per zin.

Alleen tijdens de ontwikkeling, op deze pc. Het pakket bevat alleen de gemaakte audio en
lessen/<hoofdstuk>/audio/index.json (zin → bestand); `leerpad/engine/audio.py` speelt die af.

Er is bewust geen standaardstem: de keuze is aan Kevin (D-28). Draaien met de omgeving van
de gekozen engine, bijvoorbeeld:

    tools\\stem\\.venv-piper\\Scripts\\python.exe tools\\stem\\maak_audio.py --engine piper --stem nl_NL-alex-medium
    tools\\stem\\.venv-chatterbox\\Scripts\\python.exe tools\\stem\\maak_audio.py --engine chatterbox --stem eigen --referentie opname.wav

Cache op hash (engine + stem + referentie + lexiconversie + zin na lexicon): alleen nieuwe of
gewijzigde zinnen worden opnieuw ingesproken. Elk fragment krijgt een duurcontrole; fragmenten
die veel langer of korter zijn dan verwacht, komen in audio/controle.json om na te luisteren.
"""

import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

HIER = Path(__file__).resolve().parent
PROJECT = HIER.parents[1]
sys.path.insert(0, str(PROJECT))

from leerpad.engine import lesloader  # noqa: E402
from leerpad.vendor import yaml  # noqa: E402

MODELLEN = HIER / "modellen"
WOORDEN_PER_SECONDE = 2.9   # ± 175 woorden per minuut; alleen voor de duurcontrole


# --- engines (pas geladen als ze gekozen zijn) ----------------------------------------------

class Piper:
    def __init__(self, stem, referentie=None):
        from piper import PiperVoice
        self.voice = PiperVoice.load(MODELLEN / "piper" / f"{stem}.onnx")

    def spreek(self, tekst):
        stukken = list(self.voice.synthesize(tekst))
        return np.concatenate([s.audio_float_array for s in stukken]), stukken[0].sample_rate


class Chatterbox:
    def __init__(self, stem, referentie=None):
        import torch
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        self.torch = torch
        self.model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
        self.referentie = referentie

    def spreek(self, tekst):
        self.torch.manual_seed(42)
        kwargs = {"language_id": "nl", "exaggeration": 0.5, "cfg_weight": 0.5, "temperature": 0.8}
        if self.referentie:
            kwargs["audio_prompt_path"] = str(self.referentie)
        return self.model.generate(tekst, **kwargs).squeeze().cpu().numpy(), self.model.sr


class Parkiet:
    def __init__(self, stem, referentie=None):
        import torch
        from transformers import AutoProcessor, DiaForConditionalGeneration
        self.torch = torch
        self.processor = AutoProcessor.from_pretrained("pevers/parkiet")
        self.model = DiaForConditionalGeneration.from_pretrained("pevers/parkiet").to("cuda")

    def spreek(self, tekst):
        self.torch.manual_seed(42)
        invoer = "[S1] " + tekst.lower()
        inputs = self.processor(text=[invoer], padding=True, return_tensors="pt").to("cuda")
        uit = self.model.generate(**inputs, max_new_tokens=1024, guidance_scale=3.0, temperature=1.8, top_p=0.9, top_k=50)
        audio = self.processor.batch_decode(uit)[0]
        audio = audio.float().cpu().numpy() if hasattr(audio, "cpu") else np.asarray(audio, dtype=np.float32)
        return audio, self.processor.feature_extractor.sampling_rate


ENGINES = {"piper": Piper, "chatterbox": Chatterbox, "parkiet": Parkiet}


# --- tekst, lexicon en cache ----------------------------------------------------------------

def alle_zinnen(les):
    zinnen = []
    for waarde in les["_teksten"].values():
        delen = [waarde.get("waarom", []), waarde.get("hoe", [])] if isinstance(waarde, dict) else [waarde]
        for deel in delen:
            zinnen += [z for z in deel if z not in zinnen]
    return zinnen


def laad_lexicon(engine):
    data = yaml.safe_load((HIER / "lexicon.yaml").read_text(encoding="utf-8")) or {}
    regels = dict(data.get("algemeen") or {})
    regels.update(data.get(engine) or {})
    return str(data.get("versie", 1)), regels


def pas_lexicon_toe(zin, regels):
    """Vervang hele woorden/woordgroepen; langste eerst, zodat 'Edit Mode' vóór 'Edit' gaat.

    Een min vóór een getal staat in de ondertitel als teken ("X -3"), want dat typt de student.
    De stem zegt het voluit (issue #11).
    """
    zin = re.sub(r"(?<![\w.])-(?=\d)", "min ", zin)
    for term in sorted(regels, key=len, reverse=True):
        zin = re.sub(rf"(?<![\w-]){re.escape(term)}(?![\w-])", regels[term], zin)
    return zin


def sleutel(engine, stem, referentie_hash, lexiconversie, uitspraak):
    bron = "\x1f".join((engine, stem, referentie_hash, lexiconversie, uitspraak))
    return hashlib.sha1(bron.encode("utf-8")).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--engine", required=True, choices=sorted(ENGINES))
    parser.add_argument("--stem", required=True, help="bijv. nl_NL-alex-medium, of een eigen naam bij een referentie")
    parser.add_argument("--referentie", type=Path, help="opname van een stem met toestemming (Chatterbox/Parkiet)")
    parser.add_argument("--lessen", type=Path, default=PROJECT / "lessen")
    parser.add_argument("--uit", type=Path, help="andere uitvoermap (test); standaard lessen/<hoofdstuk>/audio")
    parser.add_argument("--alleen", help="alleen dit hoofdstuk, bijv. h01-ruimte")
    args = parser.parse_args()

    lexiconversie, regels = laad_lexicon(args.engine)
    referentie_hash = hashlib.sha1(args.referentie.read_bytes()).hexdigest()[:12] if args.referentie else "-"
    engine = None

    for les in lesloader.laad_lessen(args.lessen):
        if args.alleen and les["id"] != args.alleen:
            continue
        map_ = (args.uit / les["id"]) if args.uit else les["_map"] / "audio"
        map_.mkdir(parents=True, exist_ok=True)
        index, controle, nieuw = {}, {}, 0
        for zin in alle_zinnen(les):
            uitspraak = pas_lexicon_toe(zin, regels)
            naam = f"{sleutel(args.engine, args.stem, referentie_hash, lexiconversie, uitspraak)}.ogg"
            index[zin] = naam
            pad = map_ / naam
            if not pad.exists():
                if engine is None:
                    engine = ENGINES[args.engine](args.stem, args.referentie)
                start = time.perf_counter()
                audio, samplerate = engine.spreek(uitspraak)
                audio = np.asarray(audio, dtype=np.float32).squeeze()
                piek = float(np.max(np.abs(audio))) if audio.size else 0.0
                if piek > 0:
                    audio = audio / piek * 0.89
                sf.write(pad, audio, samplerate, format="OGG", subtype="VORBIS")
                nieuw += 1
                print(f"{les['id']}: {len(audio) / samplerate:.1f} s in {time.perf_counter() - start:.1f} s  {zin[:60]}", flush=True)
            duur = sf.info(pad).duration
            verwacht = len(uitspraak.split()) / WOORDEN_PER_SECONDE
            if not 0.5 * verwacht <= duur <= 1.8 * verwacht + 1.0:
                controle[zin] = {"bestand": naam, "duur_s": round(duur, 2), "verwacht_s": round(verwacht, 2)}
        for oud in map_.glob("*.ogg"):  # fragmenten van zinnen die niet meer bestaan
            if oud.name not in index.values():
                oud.unlink()
        (map_ / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
        (map_ / "controle.json").write_text(json.dumps(controle, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{les['id']}: {len(index)} zinnen, {nieuw} nieuw ingesproken, {len(controle)} om na te luisteren", flush=True)


if __name__ == "__main__":
    main()
