# SPDX-License-Identifier: GPL-3.0-or-later
"""Stem afspelen via aud (D-10): één audiobestand per zin.

Het audiobestand bij een zin staat in lessen/<hoofdstuk>/audio/index.json (zin → bestand).
Dat bestand maakt de stem-pipeline in tools/stem; zolang er geen stem gekozen is (D-28),
zijn er geen bestanden en toont de motor alleen ondertitels.
"""

import aud

_apparaat = None
_handle = None


def _apparaat_():
    global _apparaat
    if _apparaat is None:
        try:
            _apparaat = aud.Device()
        except Exception:  # geen geluidskaart: dan alleen ondertitels
            _apparaat = False
    return _apparaat


def bestand(les, zin):
    naam = les.get("_audio", {}).get(zin)
    if not naam:
        return None
    pad = les["_map"] / "audio" / naam
    return pad if pad.exists() else None


def leesduur(zin):
    """Hoe lang een ondertitel minstens blijft staan als er geen audio is (± 160 woorden per minuut)."""
    return max(2.0, 0.8 + 0.38 * len(zin.split()))


def duur(les, zin):
    pad = bestand(les, zin)
    if pad is None:
        return leesduur(zin)
    try:
        geluid = aud.Sound(str(pad))
        return max(1.0, geluid.length / geluid.specs[0] + 0.4)
    except Exception:
        return leesduur(zin)


def speel(les, zin):
    global _handle
    stop()
    pad = bestand(les, zin)
    apparaat = _apparaat_()
    if pad is None or not apparaat:
        return
    try:
        _handle = apparaat.play(aud.Sound(str(pad)))
    except Exception:
        _handle = None


def stop():
    global _handle
    if _handle is not None:
        try:
            _handle.stop()
        except Exception:
            pass
        _handle = None
