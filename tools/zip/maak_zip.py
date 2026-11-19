"""Maakt dist/Axionomy-<versie>.zip: portable Blender 5.2.3 plus de lesmotor en de lessen.

Zonder tests en Python-caches. Gebruik vanuit de projectmap (of dubbelklik Maak-Zip.bat):
    python tools/zip/maak_zip.py

Met --met-ai komt ook de map ai/ erin (D-70): dan is de zip ongeveer 2 GB groter en heet hij ...-met-AI.zip.
Met --test wordt het een testversie (D-78): met de knop Feedback, en de naam ...-test.zip. Studenten
krijgen de gewone zip.
Met --comiccon wordt het de Comic Con-editie voor de stand (D-89): dist/Axionomy-ComicCon-<versie>.zip, met
Blender, comiccon/ (met de tests, voor Meet-Tijden.bat) en Start-ComicCon.bat, zonder lesmotor en lessen.
Alles behalve Blender komt uit de laatste commit.
"""
import re
import sys
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
ROOT = HIER.parents[1]
VERSIE = re.search(r'VERSIE = "([^"]+)"', (ROOT / "leerpad" / "__init__.py").read_text(encoding="utf-8")).group(1)
NAAM = f"Axionomy-{VERSIE}"
DOEL = ROOT / "dist" / f"{NAAM}.zip"

# Komt als testversie.txt in de testzip; daaraan herkent de motor een testversie (leerpad/engine/testfeedback.py).
TESTVERSIE = """Dit is een TESTVERSIE van Axionomy.

Rechtsboven in de balk staat de knop Feedback. Zie je iets dat niet werkt, onduidelijk is
of beter kan? Klik op Feedback, Opmerking maken, kies wat voor opmerking het is en typ een
zin. Het hoofdstuk, de stap en een schermafdruk gaan vanzelf mee.

Klaar met testen? Kies Feedback, Feedback versturen. Er komt een zip in de map
Afbeeldingen\\Axionomy\\Feedback, en die map gaat open. Mail die zip naar Kevin.

Er gaat niets via internet. Je voortgang verandert niet door een opmerking.

---

This is a TEST VERSION of Axionomy. Top right in the bar is the Feedback button: Write a
Comment saves a remark with the chapter, the step and a screenshot. When you are done,
choose Send Feedback: a zip appears in Pictures\\Axionomy\\Feedback. Email it to Kevin.
"""

# (bron, pad in de zip, onder de map NAAM)
ONDERDELEN = [
    (ROOT / "Start.bat", "Start.bat"),
    (HIER / "LEESMIJ.txt", "LEESMIJ.txt"),
    (ROOT / "app_template_scripts", "app_template_scripts"),
    (ROOT / "leerpad", "leerpad"),
    (ROOT / "lessen", "lessen"),
    (ROOT / "app" / "blender", "app/blender"),
]


def bestanden(bron, doel):
    if bron.is_file():
        yield bron, doel
        return
    for pad in sorted(bron.rglob("*")):
        relatief = pad.relative_to(bron)
        if not pad.is_file() or "__pycache__" in relatief.parts or pad.suffix == ".pyc":
            continue
        if doel == "leerpad" and relatief.parts[0] == "tests":
            continue
        if doel == "app_template_scripts" and "AxionomyComicCon" in relatief.parts:
            continue  # de Comic Con-editie hoort niet in de zip voor studenten (D-79)
        yield pad, f"{doel}/{relatief.as_posix()}"


def inhoud(pad, doel):
    data = pad.read_bytes()
    # Eigen tekstbestanden met Windows-regeleinden; die van Blender blijven ongemoeid.
    if not doel.startswith("app/") and pad.suffix in (".bat", ".txt"):
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return data


SJABLOON_CC = "app_template_scripts/startup/bl_app_templates_system/AxionomyComicCon"
PADEN_CC = ["Start-ComicCon.bat", "tools/zip/LEESMIJ-ComicCon.txt", SJABLOON_CC, "comiccon", "leerpad/__init__.py"]


def uit_laatste_commit(paden=("Start.bat", "tools/zip/LEESMIJ.txt", "app_template_scripts", "leerpad", "lessen")):
    """Eigen bestanden uit de laatste commit: zo gaat onaf werk uit de werkmap niet mee."""
    tijdelijk = Path(tempfile.mkdtemp(prefix="axionomy-zip-"))
    archief = tijdelijk / "head.zip"
    subprocess.run(["git", "archive", "--format=zip", "-o", str(archief), "HEAD", "--", *paden], cwd=ROOT, check=True)
    with zipfile.ZipFile(archief) as zf:
        zf.extractall(tijdelijk / "head")
    return tijdelijk, tijdelijk / "head"


def main():
    global DOEL, NAAM, ONDERDELEN
    opruimen = None
    if "--schoon" in sys.argv:
        opruimen, bron = uit_laatste_commit()
        versie = re.search(r'VERSIE = "([^"]+)"', (bron / "leerpad" / "__init__.py").read_text(encoding="utf-8")).group(1)
        NAAM = f"Axionomy-{versie}"
        DOEL = ROOT / "dist" / f"{NAAM}.zip"
        ONDERDELEN = [(bron / "Start.bat", "Start.bat"), (bron / "tools" / "zip" / "LEESMIJ.txt", "LEESMIJ.txt"),
                      (bron / "app_template_scripts", "app_template_scripts"), (bron / "leerpad", "leerpad"),
                      (bron / "lessen", "lessen"), (ROOT / "app" / "blender", "app/blender")]
    elif "--comiccon" in sys.argv:
        if "--test" in sys.argv or "--met-ai" in sys.argv:
            sys.exit("--comiccon gaat niet samen met --test of --met-ai.")
        gewijzigd = subprocess.run(["git", "status", "--porcelain", "--", *PADEN_CC], cwd=ROOT,
                                   capture_output=True, text=True, check=True).stdout.rstrip()
        if gewijzigd:
            print("Let op, niet gecommit en dus niet in de zip:\n" + gewijzigd)
        opruimen, bron = uit_laatste_commit(PADEN_CC)
        versie = re.search(r'VERSIE = "([^"]+)"', (bron / "leerpad" / "__init__.py").read_text(encoding="utf-8")).group(1)
        NAAM = f"Axionomy-ComicCon-{versie}"
        DOEL = ROOT / "dist" / f"{NAAM}.zip"
        ONDERDELEN = [(bron / "Start-ComicCon.bat", "Start-ComicCon.bat"),
                      (bron / "tools" / "zip" / "LEESMIJ-ComicCon.txt", "LEESMIJ.txt"),
                      (bron / SJABLOON_CC, SJABLOON_CC), (bron / "comiccon", "comiccon"),
                      (ROOT / "app" / "blender", "app/blender")]
    test = "--test" in sys.argv
    if test:
        NAAM = f"{NAAM}-test"
        DOEL = DOEL.with_name(f"{NAAM}.zip")
    if "--met-ai" in sys.argv:
        if not (ROOT / "ai" / "ai.json").exists():
            sys.exit("De map ai/ ontbreekt: maak die met tools/feedback/maak_ai_map.py.")
        ONDERDELEN.append((ROOT / "ai", "ai"))
        DOEL = DOEL.with_name(f"{NAAM}-met-AI.zip")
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
        if test:
            zf.writestr(f"{NAAM}/testversie.txt", TESTVERSIE.replace("\n", "\r\n"))
            aantal += 1
    tijdelijk.replace(DOEL)
    if opruimen is not None:
        shutil.rmtree(opruimen, ignore_errors=True)
    print(f"{DOEL} ({aantal} bestanden, {DOEL.stat().st_size / 1e6:.0f} MB)")


if __name__ == "__main__":
    main()
