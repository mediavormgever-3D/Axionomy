# SPDX-License-Identifier: GPL-3.0-or-later
"""Hulp voor scenariotests in een echt Blender-venster: stappen na elkaar, met wachten ertussen.

Een scenario is een generator die getallen (seconden wachten) of functies (wachten tot waar) oplevert.
Schermafdrukken: op Linux met ImageMagick (import -window root), anders met Blenders eigen screenshot.
"""

import os
import subprocess
import sys
import time
import traceback

import bpy

UIT = os.environ.get("COMICCON_TEST_UIT", "testresultaten/comiccon")
_fouten = []


def schermafdruk(naam):
    os.makedirs(UIT, exist_ok=True)
    pad = os.path.join(UIT, naam + ".png")
    if sys.platform.startswith("linux"):
        subprocess.run(["import", "-window", "root", pad], check=False)
    else:
        w = bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=w):
            bpy.ops.screen.screenshot(filepath=pad)
    print("SCHERMAFDRUK", pad, flush=True)


def sluit_speler():
    """Sluit Blenders filmspeler (blender -a) na een render. pkill bestaat alleen op Linux."""
    if sys.platform == "win32":
        ps = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"),
                          "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
        opdracht = ("Get-CimInstance Win32_Process -Filter \"Name = 'blender.exe'\" | "
                    "Where-Object { $_.CommandLine -like '* -a *' } | "
                    "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }")
        subprocess.run([ps, "-NoProfile", "-Command", opdracht], check=False)
    else:
        subprocess.run(["pkill", "-f", "blender.*-a "], check=False)


_muis = [0, 0]


def _event(soort, waarde, **kw):
    # Ook toetsen krijgen een plek mee: anders komen ze linksonder in het venster binnen, buiten elke editor.
    bpy.context.window_manager.windows[0].event_simulate(type=soort, value=waarde, x=_muis[0], y=_muis[1], **kw)


def typ(tekst):
    """Echte toetsaanslagen (werkt alleen met --enable-event-simulate)."""
    for teken in tekst:
        soort = teken.upper() if teken.isascii() and teken.isalpha() else 'SPACE' if teken == " " else 'A'
        _event(soort, 'PRESS', unicode=teken)
        _event(soort, 'RELEASE')


def toets(soort):
    _event(soort, 'PRESS')
    _event(soort, 'RELEASE')


def muis(x, y):
    _muis[:] = [int(x), int(y)]
    _event('MOUSEMOVE', 'NOTHING')


def klik(x, y):
    muis(x, y)
    _event('LEFTMOUSE', 'PRESS')
    _event('LEFTMOUSE', 'RELEASE')


def controleer(waar, tekst):
    print(("OK   " if waar else "FOUT ") + tekst, flush=True)
    if not waar:
        _fouten.append(tekst)


def draai(scenario, max_seconden=900):
    gen = scenario()
    begin = time.monotonic()
    wacht = {"tot": 0.0, "voorwaarde": None, "sinds": 0.0}

    def stap():
        try:
            if time.monotonic() - begin > max_seconden:
                controleer(False, "scenario duurde te lang")
                return eind()
            if wacht["voorwaarde"] is not None:
                if not wacht["voorwaarde"]():
                    if time.monotonic() - wacht["sinds"] > 300:
                        controleer(False, "wachten duurde te lang")
                        return eind()
                    return 0.2
                wacht["voorwaarde"] = None
            if time.monotonic() < wacht["tot"]:
                return 0.1
            item = next(gen)
            if callable(item):
                wacht["voorwaarde"], wacht["sinds"] = item, time.monotonic()
                return 0.1
            wacht["tot"] = time.monotonic() + float(item or 0)
            return 0.05
        except StopIteration:
            return eind()
        except Exception:
            traceback.print_exc()
            controleer(False, "uitzondering in het scenario")
            return eind()

    def eind():
        print("RESULTAAT", "GESLAAGD" if not _fouten else f"MISLUKT ({len(_fouten)})", flush=True)
        for f in _fouten:
            print("  -", f, flush=True)
        os._exit(0 if not _fouten else 1)

    bpy.app.timers.register(stap, first_interval=1.0)
