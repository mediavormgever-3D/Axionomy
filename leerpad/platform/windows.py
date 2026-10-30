# SPDX-License-Identifier: GPL-3.0-or-later
"""Windows: gebruikersmap, map Afbeeldingen en een map openen in Verkenner."""

import ctypes
import os
import uuid
from pathlib import Path

from .. import NAAM

# Bekende map "Afbeeldingen"; staat bij OneDrive-gebruikers vaak ergens anders dan ~/Pictures.
_FOLDERID_PICTURES = "{33E28130-4E1E-4676-835A-98395C3BC3BB}"


def gebruikersmap():
    """%APPDATA%\\Blenama4D, of de map waar Start.bat (of een test) Blender naartoe stuurde."""
    blender = os.environ.get("BLENDER_USER_RESOURCES")
    if blender:
        return Path(blender).parent
    return Path(os.environ["APPDATA"]) / NAAM


def _bekende_map(guid):
    class GUID(ctypes.Structure):
        _fields_ = [("Data1", ctypes.c_uint32), ("Data2", ctypes.c_uint16),
                    ("Data3", ctypes.c_uint16), ("Data4", ctypes.c_ubyte * 8)]

    u = uuid.UUID(guid)
    g = GUID(u.fields[0], u.fields[1], u.fields[2], (ctypes.c_ubyte * 8)(*u.bytes[8:]))
    pad = ctypes.c_wchar_p()
    try:
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(pad)) != 0:
            return None
        return Path(pad.value)
    except OSError:
        return None
    finally:
        if pad:
            ctypes.windll.ole32.CoTaskMemFree(pad)


def afbeeldingenmap():
    """Afbeeldingen\\Blenama4D: hier komen de voortgangskaarten (D-19)."""
    eigen = os.environ.get("LEERPAD_AFBEELDINGEN")  # voor tests
    if eigen:
        return Path(eigen)
    return (_bekende_map(_FOLDERID_PICTURES) or Path.home() / "Pictures") / NAAM


def open_map(pad):
    if os.environ.get("LEERPAD_GEEN_VERKENNER"):  # tests openen geen vensters
        return
    try:
        os.startfile(str(pad))
    except OSError:
        pass
