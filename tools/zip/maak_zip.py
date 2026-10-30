"""Maakt dist/Blenama4D-PoC-<versie>.zip: portable Blender 5.2.3 plus de PoC.

Zonder tests, testresultaten en Python-caches. Gebruik vanuit de projectmap:
    python tools/zip/maak_zip.py
"""
import sys
import zipfile
from pathlib import Path

VERSIE = "0.3"
HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[1]
NAAM = f"Blenama4D-PoC-{VERSIE}"
DOEL = ROOT / "dist" / f"{NAAM}.zip"

# (bron, pad in de zip, onder de map NAAM)
ONDERDELEN = [
    (HIER / "Start-Blenama4D.bat", "Start-Blenama4D.bat"),
    (HIER / "LEESMIJ.txt", "LEESMIJ.txt"),
    (ROOT / "poc" / "Start-PoC.bat", "poc/Start-PoC.bat"),
    (ROOT / "poc" / "app_template_scripts", "poc/app_template_scripts"),
    (ROOT / "poc" / "poc_leerpad", "poc/poc_leerpad"),
    (ROOT / "app" / "blender", "app/blender"),
]


def bestanden(bron, doel):
    if bron.is_file():
        yield bron, doel
        return
    for pad in sorted(bron.rglob("*")):
        relatief = pad.relative_to(bron)
        if pad.is_file() and "__pycache__" not in relatief.parts and pad.suffix != ".pyc":
            yield pad, f"{doel}/{relatief.as_posix()}"


def inhoud(pad, doel):
    data = pad.read_bytes()
    # Eigen tekstbestanden met Windows-regeleinden; die van Blender blijven ongemoeid.
    if not doel.startswith("app/") and pad.suffix in (".bat", ".txt"):
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return data


def main():
    if not (ROOT / "app" / "blender" / "blender.exe").exists():
        sys.exit("app/blender/blender.exe ontbreekt: zet eerst de portable Blender 5.2.3 in app/blender.")
    ontbreekt = [str(bron) for bron, _ in ONDERDELEN if not bron.exists()]
    if ontbreekt:
        sys.exit("Ontbreekt: " + ", ".join(ontbreekt))
    DOEL.parent.mkdir(exist_ok=True)
    tijdelijk = DOEL.with_suffix(".zip.tmp")
    aantal = 0
    with zipfile.ZipFile(tijdelijk, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for bron, doel in ONDERDELEN:
            for pad, in_zip in bestanden(bron, doel):
                zf.writestr(f"{NAAM}/{in_zip}", inhoud(pad, in_zip), compress_type=zipfile.ZIP_DEFLATED)
                aantal += 1
    tijdelijk.replace(DOEL)
    print(f"{DOEL} ({aantal} bestanden, {DOEL.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
