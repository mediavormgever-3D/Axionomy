# SPDX-License-Identifier: GPL-3.0-or-later
"""Maak de map ai/ (het optionele AI-pakket) uit de gemeten bestanden, en desgewenst de zip.

    python -I -X utf8 tools/feedback/maak_ai_map.py [--zip] [--llama-zip <zip van llama.cpp>]

Zet-Op.bat zet het model al in ai/model en geeft de zip van llama.cpp mee. Anders is de bron
testresultaten/feedback (llama-cpu en imajev-2b, met SHA-256 gecontroleerd bij het downloaden).
De zip pak je uit in de map van Blenama4D, naast Start.bat. Zonder deze map werkt alles gewoon door.
"""

import argparse
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRON = ROOT / "testresultaten" / "feedback"
DOEL = ROOT / "ai"
MODELLEN = ("imajev-2b-Q4_K_M.gguf", "imajev-2b-mmproj-f16.gguf")
VERSIE = re.search(r'VERSIE = "([^"]+)"', (ROOT / "leerpad" / "__init__.py").read_text(encoding="utf-8")).group(1)

INSTELLINGEN = {"server": "llama/llama-server.exe", "model": "model/imajev-2b-Q4_K_M.gguf", "mmproj": "model/imajev-2b-mmproj-f16.gguf",
                "temperatuur": 1.646, "beeld": [480, 360], "threads": 0, "versneller": ""}

LEESMIJ = """Blenama4D: AI-pakket (optioneel)
================================

Hiermee kijkt een klein model mee bij de creatieve opdrachten aan het eind van een hoofdstuk.
Zonder dit pakket werkt Blenama4D gewoon: dan krijgt de student alleen de controles op de scene,
en vragen om zelf te kijken.

INSTALLEREN
Pak deze zip uit in de map van Blenama4D, zodat de map "ai" naast Start.bat staat.
Er wordt niets geinstalleerd en er zijn geen adminrechten nodig.

WAT HET DOET
- Alleen formatief: geen cijfer, geen invloed op de voortgang, niets op de voortgangskaart.
- Het model beantwoordt vaste ja/nee-vragen over een klein beeld. De tips schreef een mens.
- Alles blijft op dit apparaat. Het beeld wordt na gebruik weggegooid. Er is geen internet nodig.
- Het model gaat na 5 minuten zonder vraag uit het geheugen. Het stopt ook als Blender stopt.

NODIG
- Ongeveer 2 GB schijfruimte en 3 GB vrij werkgeheugen. Is er te weinig vrij, dan vraagt
  Blenama4D de student om zelf te kijken.

EEN WERKPLEK VAN SCHOOL GEBRUIKEN
Maak op de laptop van de student %APPDATA%\\Blenama4D\\ai.json met:
  {"op_afstand": "http://adres-van-de-werkplek:8791", "sleutel": "afgesproken-sleutel"}
De render gaat dan over het schoolnetwerk naar de werkplek. Start daar llama-server met
--host, --port en --api-key. Overleg dit eerst met de privacyfunctionaris.

HOE SNEL IS HET OP DEZE LAPTOP?
Dubbelklik op Meet-snelheid.bat. Na ongeveer een minuut zie je de tijd per vraag en het geheugen.

BRONNEN EN LICENTIES: zie LICENTIES.txt
"""

METEN = """@echo off
rem Meet hoe snel het AI-pakket is op deze laptop. Er gaat niets dit apparaat af.
set "HIER=%~dp0"
set "PYTHON=%HIER%..\\app\\blender\\5.2\\python\\bin\\python.exe"
if not exist "%PYTHON%" (
    echo Blender is niet gevonden. Staat de map ai wel naast Start.bat?
    pause
    exit /b 1
)
"%PYTHON%" -I -X utf8 "%HIER%meet_snelheid.py"
pause
"""

LICENTIES = """Model: imajev-2b (Mohit Garg), Apache-2.0, https://huggingface.co/mohit67890/imajev-2b
Basismodel: Qwen/Qwen3.5-2B, Apache-2.0
GGUF-omzetting: mindchain/imajev-2b-GGUF, Apache-2.0, https://huggingface.co/mindchain/imajev-2b-GGUF
Server: llama.cpp build b12068, MIT, https://github.com/ggml-org/llama.cpp
OpenMP-bibliotheek: zie llama/LICENSE-LLVM-OpenMP
"""


def hoort_erbij(naam):
    """Alleen de server en wat die nodig heeft, niet de andere programma's van llama.cpp."""
    return naam in ("llama-server.exe", "llama-server-impl.dll", "LICENSE-LLVM-OpenMP") or (
        naam.endswith(".dll") and not naam.endswith("-impl.dll"))


def maak_map(llama_zip=None):
    (DOEL / "llama").mkdir(parents=True, exist_ok=True)
    (DOEL / "model").mkdir(exist_ok=True)
    if llama_zip:
        with zipfile.ZipFile(llama_zip) as zf:
            for pad in zf.namelist():
                naam = Path(pad).name
                if hoort_erbij(naam) and not (DOEL / "llama" / naam).exists():
                    (DOEL / "llama" / naam).write_bytes(zf.read(pad))
    else:
        for pad in (BRON / "llama-cpu").iterdir():
            if hoort_erbij(pad.name) and not (DOEL / "llama" / pad.name).exists():
                shutil.copy2(pad, DOEL / "llama" / pad.name)
    for naam in MODELLEN:
        if not (DOEL / "model" / naam).exists():
            shutil.copy2(BRON / "imajev-2b" / naam, DOEL / "model" / naam)
    (DOEL / "ai.json").write_text(json.dumps(INSTELLINGEN, indent=1), encoding="utf-8")
    (DOEL / "LEESMIJ.txt").write_text(LEESMIJ, encoding="utf-8")
    (DOEL / "LICENTIES.txt").write_text(LICENTIES, encoding="utf-8")
    (DOEL / "Meet-snelheid.bat").write_text(METEN.replace("\\\\", "\\").replace("\n", "\r\n"), encoding="ascii")
    shutil.copy2(ROOT / "tools" / "feedback" / "ai_meet_snelheid.py", DOEL / "meet_snelheid.py")
    print("ai/ klaar:", round(sum(p.stat().st_size for p in DOEL.rglob("*") if p.is_file()) / 1e9, 2), "GB")


def maak_zip():
    doel = ROOT / "dist" / f"Blenama4D-AI-pakket-{VERSIE}.zip"
    doel.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(doel.with_suffix(".zip.tmp"), "w", zipfile.ZIP_STORED) as zf:  # het model is nauwelijks te comprimeren
        for pad in sorted(DOEL.rglob("*")):
            if pad.is_file():
                zf.write(pad, pad.relative_to(ROOT).as_posix())
    doel.with_suffix(".zip.tmp").replace(doel)
    print(doel, round(doel.stat().st_size / 1e9, 2), "GB")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--zip", action="store_true")
    p.add_argument("--llama-zip")
    args = p.parse_args()
    if any(not (DOEL / "model" / naam).exists() and not (BRON / "imajev-2b" / naam).exists() for naam in MODELLEN):
        sys.exit("Het model ontbreekt. Draai Zet-Op.bat in de projectmap.")
    maak_map(args.llama_zip)
    if args.zip:
        maak_zip()


if __name__ == "__main__":
    main()
