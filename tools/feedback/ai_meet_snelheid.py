# SPDX-License-Identifier: GPL-3.0-or-later
"""Hoe snel is het AI-pakket op deze laptop? Staat in het pakket als ai/meet_snelheid.py (Meet-snelheid.bat).

Stuurt drie keer dezelfde vraag met een klein testbeeld naar het model en toont de tijden en het geheugen.
Alleen standaard-Python en het model uit deze map; er gaat niets dit apparaat af.
"""

import base64
import json
import os
import platform
import socket
import struct
import subprocess
import time
import urllib.error
import urllib.request
import zlib
from pathlib import Path

HIER = Path(__file__).resolve().parent
LAAG = 0x00004000
GEEN_VENSTER = 0x08000000


def testbeeld(breedte, hoogte):
    """Een kleurverloop als PNG, met alleen de standaardbibliotheek."""
    rijen = bytearray()
    for y in range(hoogte):
        rijen.append(0)
        for x in range(breedte):
            rijen += bytes((x * 255 // breedte, y * 255 // hoogte, 120))

    def blok(soort, data):
        return struct.pack(">I", len(data)) + soort + data + struct.pack(">I", zlib.crc32(soort + data))

    return (b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", breedte, hoogte, 8, 2, 0, 0, 0))
            + blok(b"IDAT", zlib.compress(bytes(rijen))) + blok(b"IEND", b""))


def post(adres, pad, data=None, wacht=300):
    verzoek = urllib.request.Request(adres + pad, json.dumps(data).encode() if data is not None else None, {"Content-Type": "application/json"})
    with urllib.request.urlopen(verzoek, timeout=wacht) as r:
        return json.load(r)


def piek_mb(pid):
    uit = subprocess.run(["powershell", "-NoProfile", "-Command", f"[math]::Round((Get-Process -Id {pid}).PeakWorkingSet64/1MB)"],
                         capture_output=True, text=True, creationflags=GEEN_VENSTER)
    return uit.stdout.strip()


def main():
    s = json.loads((HIER / "ai.json").read_text(encoding="utf-8"))
    breedte, hoogte = s["beeld"]
    beeld = base64.b64encode(testbeeld(breedte, hoogte)).decode()
    with socket.socket() as vrij:
        vrij.bind(("127.0.0.1", 0))
        poort = vrij.getsockname()[1]
    threads = int(s.get("threads") or 0) or max(2, min(8, (os.cpu_count() or 4) // 2))
    print(f"Processor: {platform.processor()}\nLogische kernen: {os.cpu_count()}, gebruikt: {threads} threads\nBeeld: {breedte}x{hoogte}\n")
    print("Model laden...", flush=True)
    begin = time.monotonic()
    server = subprocess.Popen([str(HIER / s["server"]), "-m", str(HIER / s["model"]), "--mmproj", str(HIER / s["mmproj"]), "--host", "127.0.0.1", "--port", str(poort),
                               "-c", "2048", "-np", "1", "-t", str(threads), "-ngl", "0", "--no-mmproj-offload"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=str((HIER / s["server"]).parent), creationflags=LAAG | GEEN_VENSTER)
    adres = f"http://127.0.0.1:{poort}"
    try:
        while True:
            try:
                post(adres, "/health", wacht=2)
                break
            except (urllib.error.URLError, ConnectionError, TimeoutError):
                if server.poll() is not None:
                    raise SystemExit(f"De server stopte met code {server.returncode}.") from None
                time.sleep(0.25)
        print(f"Laden: {time.monotonic() - begin:.1f} s\n", flush=True)
        marker = post(adres, "/props")["media_marker"]
        prompt = f"<|im_start|>user\n{marker}State: {{}}\nQuestion: Does the image show a house?\nA: yes\nB: no\nC: unknown<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
        tijden = []
        for i in range(3):
            t0 = time.monotonic()
            post(adres, "/completion", {"prompt": {"prompt_string": prompt, "multimodal_data": [beeld]}, "n_predict": 1, "temperature": 0, "cache_prompt": False})
            tijden.append(time.monotonic() - t0)
            print(f"Vraag {i + 1}: {tijden[-1]:.1f} s", flush=True)
        print(f"\nPer vraag: ongeveer {sorted(tijden)[1]:.1f} s. Een tip kost een tot vijf vragen.\nPiek werkgeheugen: {piek_mb(server.pid)} MB")
    finally:
        server.terminate()


if __name__ == "__main__":
    main()
