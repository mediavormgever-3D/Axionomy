# SPDX-License-Identifier: GPL-3.0-or-later
"""Meet lokale AI-feedback: start llama-server, stuur renders met een opdracht, bewaar antwoord en tijden.

    python -I tools/feedback/meet.py --conditie gpu --variant feiten [--gevallen a,b] [--herhaal 3]

Alleen formatief: het model geeft een tip aan de student, geen cijfer. Draait op lage prioriteit.
De bestanden staan in testresultaten/feedback (niet in git). Stdlib, dus ook met de Python van Blender.
"""

import argparse
import base64
import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "testresultaten" / "feedback"
MODEL = ROOT / "model" / "gemma-4-E2B-it-Q4_0.gguf"
MMPROJ = ROOT / "model" / "mmproj-gemma-4-E2B-it-Q8_0.gguf"
POORT = 8791
LAAG = 0x00004000  # BELOW_NORMAL_PRIORITY_CLASS
GEEN_VENSTER = 0x08000000

CONDITIES = {
    "gpu": ("llama-vulkan", ["-ngl", "99", "--device", "Vulkan0", "-t", "4"]),
    "igpu": ("llama-vulkan", ["-ngl", "99", "--device", "Vulkan1", "-t", "4"]),
    "cpu4": ("llama-cpu", ["-ngl", "0", "-t", "4", "--no-mmproj-offload"]),
    "cpu8": ("llama-cpu", ["-ngl", "0", "-t", "8", "--no-mmproj-offload"]),
}

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["wat_ik_zie", "past", "wat_goed_is", "ontbreekt", "tip"],
          "properties": {"wat_ik_zie": {"type": "string"}, "past": {"type": "string", "enum": ["ja", "deels", "nee"]},
                         "wat_goed_is": {"type": "string"}, "ontbreekt": {"type": "array", "items": {"type": "string"}},
                         "tip": {"type": "string"}}}

SYSTEEM = """Je bent een vriendelijke Blender-coach voor mbo-studenten die net beginnen. Een student laat je zijn werk zien en wil zelf verder leren.
Regels:
- Geef geen cijfer en geen oordeel over de student.
- Beschrijf alleen wat echt te zien is.{feitregel}
- Geef precies één tip, die de student nu meteen kan doen. Gebruik daarvoor alleen wat de student al kent: {kent}.
- Is de opdracht helemaal af? Geef dan een tip om het nog mooier te maken.
- Schrijf eenvoudig Nederlands en spreek de student aan met "je". Engelse Blender-woorden blijven Engels.
Antwoord alleen met JSON met deze velden:
wat_ik_zie: één korte zin over wat je ziet.
past: "ja" als alles uit de opdracht er is, "deels" als een deel er is, "nee" als het er niet op lijkt.
wat_goed_is: één korte zin over iets wat echt goed is.
ontbreekt: lijst met wat uit de opdracht nog ontbreekt (leeg als alles er is).
tip: één korte, concrete tip."""

SYSTEM_EN = """You are a friendly Blender coach for vocational students who are just starting. A student shows you their work and wants to keep learning on their own.
Rules:
- Do not give a grade or judge the student.
- Only describe what can really be seen.{feitregel}
- Give exactly one tip the student can do right now. Use only what the student already knows: {kent}.
- Is the assignment completely done? Then give a tip to make it even nicer.
- Write plain English and address the student as "you".
Answer only with JSON with these fields (keep the field names):
wat_ik_zie: one short sentence about what you see.
past: "ja" if everything from the assignment is there, "deels" if part of it is there, "nee" if it looks nothing like it.
wat_goed_is: one short sentence about something that is really good.
ontbreekt: list of what is still missing from the assignment (empty if everything is there).
tip: one short, concrete tip."""

SYSTEEM_KEUZE = """Je bent een vriendelijke Blender-coach voor mbo-studenten die net beginnen. Je kijkt naar het werk van een student en kiest de tip die nu het meest helpt.
Regels:
- Beschrijf alleen wat echt te zien is, in één korte zin.
- De feiten uit de scene zijn altijd waar. Staat iets niet in de feiten, dan is het er niet.
- Kies precies één tip uit de lijst, op nummer. Kies de tip die past bij wat er nu te zien is, niet de vriendelijkste.
Antwoord alleen met JSON met deze velden:
wat_ik_zie: één korte zin over wat je ziet, in eenvoudig Nederlands.
tip_nummer: het nummer van de tip."""

FEITREGEL = "\n- De feiten uit de scene zijn altijd waar. Staat iets niet in de feiten, dan is het er niet."
FACTLINE = "\n- The facts from the scene are always true. If something is not in the facts, it is not there."


def post(pad, data, wacht=900):
    verzoek = urllib.request.Request(f"http://127.0.0.1:{POORT}{pad}", json.dumps(data).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(verzoek, timeout=wacht) as r:
        return json.load(r)


def piek_geheugen(pid):
    uit = subprocess.run(["powershell", "-NoProfile", "-Command",
                          f"$p=Get-Process -Id {pid}; '{{0}} {{1}}' -f [math]::Round($p.PeakWorkingSet64/1MB), [math]::Round($p.WorkingSet64/1MB)"],
                         capture_output=True, text=True, creationflags=GEEN_VENSTER)
    delen = uit.stdout.split()
    return {"piek_mb": int(delen[0]), "nu_mb": int(delen[1])} if len(delen) == 2 else {}


def belasting():
    uit = subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Measure-Object LoadPercentage -Average).Average"],
                         capture_output=True, text=True, creationflags=GEEN_VENSTER)
    return uit.stdout.strip()


def vraag_keuze(g, seed, testset):
    """Het model schrijft geen tip, maar kiest er een uit een lijst die een mens schreef."""
    tips = json.loads((Path(__file__).parent / "tips.json").read_text(encoding="utf-8"))[g["id"].split("-")[0]]["tips"]
    lijst = "\n".join(f"{i}: {tip}" for i, tip in enumerate(tips))
    tekst = (f"Opdracht: {g['opdracht']}\nDe opdracht vraagt om: {', '.join(g['criteria'])}\n"
             f"Feiten uit de scene:\n- " + "\n- ".join(g["feiten"]) + f"\nTips om uit te kiezen:\n{lijst}")
    beeld = base64.b64encode((testset / g["render"]).read_bytes()).decode()
    schema = {"type": "object", "additionalProperties": False, "required": ["wat_ik_zie", "tip_nummer"],
              "properties": {"wat_ik_zie": {"type": "string"}, "tip_nummer": {"type": "integer", "enum": list(range(len(tips)))}}}
    return {"messages": [{"role": "system", "content": SYSTEEM_KEUZE},
                         {"role": "user", "content": [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{beeld}"}},
                                                      {"type": "text", "text": tekst}]}],
            "temperature": 0.3, "seed": seed, "max_tokens": 160,
            "response_format": {"type": "json_schema", "json_schema": {"name": "keuze", "strict": True, "schema": schema}}}


def vraag(g, variant, seed, testset):
    if variant == "keuze":
        return vraag_keuze(g, seed, testset)
    engels = variant == "en"
    met_feiten = variant in ("feiten", "en")
    feitregel = (FACTLINE if engels else FEITREGEL) if met_feiten else ""
    systeem = (SYSTEM_EN if engels else SYSTEEM).format(feitregel=feitregel, kent=g["kent"])
    tekst = (f"Assignment (in Dutch): {g['opdracht']}\nThe assignment asks for: {', '.join(g['criteria'])}" if engels
             else f"Opdracht: {g['opdracht']}\nDe opdracht vraagt om: {', '.join(g['criteria'])}")
    if met_feiten:
        tekst += ("\nFacts from the scene:\n- " if engels else "\nFeiten uit de scene:\n- ") + "\n- ".join(g["feiten"])
    beeld = base64.b64encode((testset / g["render"]).read_bytes()).decode()
    return {"messages": [{"role": "system", "content": systeem},
                         {"role": "user", "content": [{"type": "image_url", "image_url": {"url": f"data:image/png;base64,{beeld}"}},
                                                      {"type": "text", "text": tekst}]}],
            "temperature": 0.3, "seed": seed, "max_tokens": 320,
            "response_format": {"type": "json_schema", "json_schema": {"name": "feedback", "strict": True, "schema": SCHEMA}}}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--conditie", required=True, choices=CONDITIES)
    p.add_argument("--variant", default="feiten", choices=["feiten", "zonder", "en", "keuze"])
    p.add_argument("--gevallen", default="")
    p.add_argument("--herhaal", type=int, default=1)
    p.add_argument("--uit", required=True)
    args = p.parse_args()

    testset = ROOT / "testset"
    gevallen = json.loads((testset / "testset.json").read_text(encoding="utf-8"))
    if args.gevallen:
        kies = args.gevallen.split(",")
        gevallen = [g for g in gevallen if g["id"] in kies]

    map_, opties = CONDITIES[args.conditie]
    logboek = open(ROOT / f"server_{args.conditie}.log", "w", encoding="utf-8")
    begin = time.monotonic()
    server = subprocess.Popen([str(ROOT / map_ / "llama-server.exe"), "-m", str(MODEL), "--mmproj", str(MMPROJ), "--host", "127.0.0.1",
                               "--port", str(POORT), "-c", "4096", "-np", "1", "--reasoning-budget", "0", *opties],
                              stdout=logboek, stderr=subprocess.STDOUT, creationflags=LAAG | GEEN_VENSTER)
    uit = {"conditie": args.conditie, "variant": args.variant, "antwoorden": []}
    try:
        for _ in range(600):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{POORT}/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                pass
            if server.poll() is not None:
                raise RuntimeError(f"server stopte met code {server.returncode}; zie server_{args.conditie}.log")
            time.sleep(0.5)
        uit["laadtijd_s"] = round(time.monotonic() - begin, 1)
        uit["na_laden"] = piek_geheugen(server.pid)
        print(f"{args.conditie}: geladen in {uit['laadtijd_s']} s, geheugen {uit['na_laden']}", flush=True)
        for g in gevallen:
            for herhaling in range(args.herhaal):
                t0 = time.monotonic()
                a = post("/v1/chat/completions", vraag(g, args.variant, 100 + herhaling, testset))
                duur = time.monotonic() - t0
                inhoud = a["choices"][0]["message"].get("content") or ""
                try:
                    antwoord = json.loads(inhoud)
                except ValueError:
                    antwoord = {"ongeldig": inhoud}
                t = a.get("timings", {})
                uit["antwoorden"].append({"id": g["id"], "herhaling": herhaling, "duur_s": round(duur, 1), "antwoord": antwoord,
                                          "prompt_tokens": t.get("prompt_n"), "prompt_s": round(t.get("prompt_ms", 0) / 1000, 1),
                                          "tokens": t.get("predicted_n"), "tokens_per_s": round(t.get("predicted_per_second", 0), 1)})
                print(f"  {g['id']:18} {duur:6.1f} s  {antwoord.get('past', '?'):6} {t.get('predicted_per_second', 0):5.1f} t/s", flush=True)
                (ROOT / args.uit).write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
        uit["na_afloop"] = piek_geheugen(server.pid)
        uit["cpu_belasting_na_afloop"] = belasting()
    finally:
        server.terminate()
        logboek.close()
    (ROOT / args.uit).write_text(json.dumps(uit, ensure_ascii=False, indent=1), encoding="utf-8")
    print("KLAAR", args.uit, uit.get("na_afloop"), flush=True)


main()
