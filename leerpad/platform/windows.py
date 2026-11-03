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


def vrij_geheugen_gb():
    """Hoeveel werkgeheugen is er nu vrij? None als dat niet te meten is."""
    class Status(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_uint32), ("dwMemoryLoad", ctypes.c_uint32), ("ullTotalPhys", ctypes.c_uint64),
                    ("ullAvailPhys", ctypes.c_uint64), ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
                    ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64), ("ullAvailExtendedVirtual", ctypes.c_uint64)]

    s = Status()
    s.dwLength = ctypes.sizeof(Status)
    try:
        return s.ullAvailPhys / 1024 ** 3 if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s)) else None
    except OSError:
        return None


def stop_mee_met_blender(proces):
    """Een hulpproces stopt ook als Blender crasht: een job object, daar zijn geen adminrechten voor nodig.

    Geeft de handle van de job terug; die moet blijven bestaan zolang het proces loopt.
    """
    class Basis(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64), ("LimitFlags", ctypes.c_uint32),
                    ("MinimumWorkingSetSize", ctypes.c_size_t), ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", ctypes.c_uint32),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", ctypes.c_uint32), ("SchedulingClass", ctypes.c_uint32)]

    class Teller(ctypes.Structure):
        _fields_ = [(n, ctypes.c_uint64) for n in ("a", "b", "c", "d", "e", "f")]

    class Uitgebreid(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", Basis), ("IoInfo", Teller), ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

    try:
        k = ctypes.windll.kernel32
        k.CreateJobObjectW.restype = ctypes.c_void_p
        k.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
        k.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        job = k.CreateJobObjectW(None, None)
        info = Uitgebreid()
        info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
        k.AssignProcessToJobObject(job, int(proces._handle))
        return job
    except (OSError, AttributeError):
        return None
