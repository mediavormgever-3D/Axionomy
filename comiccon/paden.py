# SPDX-License-Identifier: GPL-3.0-or-later
"""Waar de fonts staan en waar de renders naartoe gaan.

Renders komen in Afbeeldingen\\Axionomy\\Comic Con, net als de renders van Axionomy zelf (D-49).
"""

import os
import re
import sys
from pathlib import Path

PAKKET = Path(__file__).resolve().parent
FONTS = PAKKET / "fonts"

_FOLDERID_PICTURES = "{33E28130-4E1E-4676-835A-98395C3BC3BB}"


def _afbeeldingen_windows():
    import ctypes
    import uuid

    class GUID(ctypes.Structure):
        _fields_ = [("Data1", ctypes.c_uint32), ("Data2", ctypes.c_uint16),
                    ("Data3", ctypes.c_uint16), ("Data4", ctypes.c_ubyte * 8)]

    u = uuid.UUID(_FOLDERID_PICTURES)
    g = GUID(u.fields[0], u.fields[1], u.fields[2], (ctypes.c_ubyte * 8)(*u.bytes[8:]))
    pad = ctypes.c_wchar_p()
    try:
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(pad)) != 0:
            return None
        return Path(pad.value)
    except (OSError, AttributeError):
        return None
    finally:
        if pad:
            ctypes.windll.ole32.CoTaskMemFree(pad)


def uitvoermap():
    """Afbeeldingen\\Axionomy\\Comic Con (OneDrive-proof op Windows), aangemaakt als hij nog niet bestaat."""
    eigen = os.environ.get("COMICCON_UITVOER")  # voor tests
    if eigen:
        map_ = Path(eigen)
    else:
        basis = _afbeeldingen_windows() if sys.platform == "win32" else None
        map_ = (basis or Path.home() / "Pictures") / "Axionomy" / "Comic Con"
    map_.mkdir(parents=True, exist_ok=True)
    return map_


def bestandsnaam(naam, scene_titel, extensie):
    """Bijv. '2026-11-21 14.03 Daniël - Opblazen.mp4'. Alleen tekens die Windows in een bestandsnaam toestaat."""
    import time
    veilig = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", naam).strip(" .") or "naam"
    return f"{time.strftime('%Y-%m-%d %H.%M.%S')} {veilig} - {scene_titel}.{extensie}"


def open_map(pad):
    if os.environ.get("COMICCON_GEEN_VERKENNER"):
        return
    try:
        if sys.platform == "win32":
            os.startfile(str(pad))
    except OSError:
        pass
