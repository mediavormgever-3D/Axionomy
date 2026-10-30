"""Controleer alle lessen en het UI-register (schema en didactische regels, D-16).

Draait met elke Python 3, ook die in Blender zelf; er is niets extra nodig:
    app\\blender\\5.2\\python\\bin\\python.exe tools\\valideer_lessen.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from leerpad.engine import lesloader  # noqa: E402


def main():
    register, lessen, fouten = lesloader.laad_alles()
    print(f"{len(register)} UI-ID's, {len(lessen)} hoofdstukken, "
          f"{sum(len(les['stappen']) for les in lessen)} stappen")
    for fout in fouten:
        print(f"FOUT  {fout}")
    if fouten:
        sys.exit(1)
    print("Alles in orde.")


if __name__ == "__main__":
    main()
