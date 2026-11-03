# SPDX-License-Identifier: GPL-3.0-or-later
"""Hoe lang duurt één rekenstap per render op de CPU, op twee beeldgroottes?

    python -I -X utf8 tools/feedback/meet_eenpass_cpu.py --model imajev-2b --conditie cpu4
"""

import argparse
import base64
import json
import subprocess
import sys
import time
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).parent))
import meet_jev  # noqa: E402
import train_laagje  # noqa: E402
import train_eenpass  # noqa: E402

meet_jev.POORT = 8795
ROOT = meet_jev.ROOT
GEVALLEN = ["robot-half", "sneeuw-goed", "materiaal-kleur", "huis-half", "textuur-goed", "robot-goed"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="imajev-2b")
    p.add_argument("--conditie", default="cpu4")
    args = p.parse_args()
    begin = time.monotonic()
    server = train_laagje.start(args.model, args.conditie, pooling="mean")
    uit = {"model": args.model, "conditie": args.conditie, "laadtijd_s": round(time.monotonic() - begin, 1)}
    try:
        prompt = meet_jev.rendered(train_eenpass.PROMPT)
        for map_ in ("jev", "jev_klein"):
            tijden = []
            for g in GEVALLEN:
                beeld = base64.b64encode((ROOT / "testset" / map_ / f"{g}.png").read_bytes()).decode()
                t0 = time.monotonic()
                meet_jev.post("/embeddings", {"content": {"prompt_string": prompt, "multimodal_data": [beeld]}, "embd_normalize": -1})
                tijden.append(round(time.monotonic() - t0, 2))
            uit[map_] = {"tijden": tijden, "mediaan": median(tijden[1:])}
            print(map_, tijden, flush=True)
        uit["na_afloop"] = meet_jev.piek_geheugen(server.pid)
        last = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average"],
                              capture_output=True, text=True, creationflags=meet_jev.GEEN_VENSTER).stdout.strip()
        uit["cpu_belasting_na_afloop"] = last
    finally:
        server.terminate()
    (ROOT / f"eenpass_cpu_{args.model}_{args.conditie}.json").write_text(json.dumps(uit, indent=1), encoding="utf-8")
    print("KLAAR", uit, flush=True)


if __name__ == "__main__":
    main()
