# SPDX-License-Identifier: GPL-3.0-or-later
"""Meting met de echte route: de 20 testscènes in Blender, bekeken zoals de student ze ziet, en het echte AI-pakket.

    .\\leerpad\\tests\\draai_gui.ps1 -Script gui_creatief_meting.py -TimeoutSeconden 900

Niet in de regressie: dit vraagt het AI-pakket en de scenes uit tools/feedback/maak_testset.py --blend.
De uitkomst heeft dezelfde vorm als die van tools/feedback/meet_jev.py, zodat analyseer.py hem kan lezen.
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
BRON = ROOT / "testresultaten" / "feedback"
VRAGEN = json.loads((ROOT / "tools" / "feedback" / "vragen.json").read_text(encoding="utf-8"))
WEERGAVE = {"sfeer": "RENDERED"}


def laad_scene(pad):
    window = h.venster()
    scene = window.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj)
    with bpy.data.libraries.load(str(pad), link=False) as (van, naar):
        naar.objects = list(van.objects)
    for obj in naar.objects:
        if obj is not None and obj.type != 'CAMERA':
            scene.collection.objects.link(obj)
    wereld = bpy.data.worlds.get("Wereld")
    if wereld is not None:
        scene.world = wereld


def test():
    m = h.motor()
    yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    from leerpad.engine import ai_feedback, creatief
    os.environ["LEERPAD_AI_MAP"] = str(ROOT / "ai")
    h.check("AI-pakket beschikbaar", ai_feedback.beschikbaar()[0], ai_feedback.beschikbaar())
    i = [les["id"] for les in m.lessen].index("h13-groeperen")
    h.op("spring_naar", hoofdstuk="h13-groeperen")
    yield from h.wacht_tot(lambda: m.les["id"] == "h13-groeperen" and m.modus in ("demo", "stap"), 10)
    if m.modus == "demo":
        h.toets('ESC')
        yield from h.wacht_tot(lambda: m.modus == "stap", 10)
    m.voortgang["ontgrendeld"] = m.nieuw_tot(i + 1)
    m.hoofdstuk_klaar()
    yield 0.5
    testset = json.loads((BRON / "testset" / "testset.json").read_text(encoding="utf-8"))
    uit = Path(os.environ["LEERPAD_TEST_UITVOER"])
    s = ai_feedback.instellingen()
    breedte, hoogte = [int(x) for x in os.environ.get("LEERPAD_BEELD", f"{s['beeld'][0]}x{s['beeld'][1]}").split("x")]
    temperatuur = float(s["temperatuur"])
    ai_feedback._server.zorg_voor()
    resultaat = {"soort": "jev", "model": "imajev-2b", "conditie": "echte route", "route": "lm", "variant": f"viewport {breedte}x{hoogte}", "temperatuur": temperatuur,
                 "antwoorden": [], "per_beeld_s": {}}
    for g in testset:
        soort = g["id"].split("-")[0]
        laad_scene(BRON / "testset" / f"{g['id']}.blend")
        yield 0.3
        pad = creatief.vang_beeld(h.venster(), uit / f"{g['id']}-", breedte, hoogte, weergave=WEERGAVE.get(soort, "MATERIAL"))
        beeld = __import__("base64").b64encode(pad.read_bytes()).decode()
        t0 = time.monotonic()
        for nummer, vraag in enumerate(VRAGEN[soort]["vragen"]):
            k = ai_feedback._server.vraag(beeld, vraag, temperatuur)
            resultaat["antwoorden"].append({"id": g["id"], "soort": "vraag", "nummer": nummer, "kansen": [round(x, 4) for x in k], "keuzes": [k.index(max(k))], "passen_s": [0.0]})
            yield 0.01
        # analyseer.py verwacht ook een tip-regel; die kiest hier niets, de vaste regels doen dat
        resultaat["antwoorden"].append({"id": g["id"], "soort": "tip", "nummer": 0, "kansen": [1.0], "keuzes": [0], "passen_s": [0.0]})
        resultaat["per_beeld_s"][g["id"]] = round(time.monotonic() - t0, 1)
        (BRON / f"jev_2b_echt_{breedte}.json").write_text(json.dumps(resultaat, ensure_ascii=False, indent=1), encoding="utf-8")
    ai_feedback.stop()
    h.check("alle scenes gemeten", len(resultaat["per_beeld_s"]) == len(testset))
    h.rapporteer()
    bpy.ops.wm.quit_blender()


h.draai(test)
