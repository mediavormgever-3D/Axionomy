# SPDX-License-Identifier: GPL-3.0-or-later
"""Een ruwe opname netjes maken: toetsklikken en stilte eraf, en even hard als de rest.

Alleen numpy, zodat de headless tests dit zonder Blender-geluid kunnen controleren. Bewaard wordt
altijd ook de ruwe opname: deze stap kan later opnieuw, met andere instellingen.
"""

import numpy as np

DOEL_DB = -20.0          # gemiddelde luidheid van de stem
PIEK_DB = -1.0           # nooit harder dan dit
MAX_VERSTERKING_DB = 24  # een heel zachte opname niet oneindig opblazen (dan hoor je vooral ruis)
KLIK_BEGIN = 0.12        # seconden: hier zit de toetsaanslag waarmee de opname begon
KLIK_EIND = 0.18
MARGE_BEGIN = 0.10       # seconden stilte die blijft staan, zodat een zin niet afgekapt klinkt
MARGE_EIND = 0.22
VENSTER = 0.02
WOORDEN_PER_SECONDE = 2.6


def _db(waarde):
    return 20.0 * np.log10(max(float(waarde), 1e-9))


def _zonder_gerommel(x, sr):
    """Haal gelijkstroom en laag gerommel weg: het signaal min zijn lopend gemiddelde (± 80 Hz)."""
    breedte = max(3, int(sr / 80))
    som = np.cumsum(np.insert(x, 0, 0.0))
    gemiddeld = (som[breedte:] - som[:-breedte]) / breedte
    rand = (breedte - 1) // 2
    gemiddeld = np.pad(gemiddeld, (rand, len(x) - len(gemiddeld) - rand), mode="edge")
    return x - gemiddeld


def _stemvensters(x, sr):
    """(rms per venster, venstergrootte, is_stem per venster)."""
    grootte = max(1, int(sr * VENSTER))
    aantal = len(x) // grootte
    if aantal == 0:
        return np.zeros(0), grootte, np.zeros(0, dtype=bool)
    blokken = x[:aantal * grootte].reshape(aantal, grootte)
    rms = np.sqrt(np.mean(blokken * blokken, axis=1))
    grens = max(float(np.percentile(rms, 10)) * 4.0, 10 ** (-48 / 20))
    is_stem = rms > grens
    # Eén los venster (een tik) is geen stem: minstens twee op een rij.
    samen = is_stem & (np.roll(is_stem, 1) | np.roll(is_stem, -1))
    samen[0] = is_stem[0] and is_stem[1] if aantal > 1 else False
    samen[-1] = is_stem[-1] and is_stem[-2] if aantal > 1 else False
    return rms, grootte, samen


def verwerk(x, sr, tekst=None):
    """Ruw (float, mono) → {"audio", "duur", "stem_db", "piek_ruw", "waarschuwingen"}.

    `audio` is None als er geen stem te horen is. Waarschuwingen zijn codes; de pagina zet ze om
    in een zin voor de spreker.
    """
    x = np.asarray(x, dtype=np.float32)
    if x.ndim == 2:
        x = x.mean(axis=1)
    waarschuwingen = []
    piek_ruw = float(np.max(np.abs(x))) if len(x) else 0.0
    begin, eind = int(KLIK_BEGIN * sr), int(KLIK_EIND * sr)
    x = x[begin:len(x) - eind] if len(x) > begin + eind else np.zeros(0, dtype=np.float32)
    if len(x) < sr * VENSTER * 3:
        return {"audio": None, "duur": 0.0, "stem_db": None, "piek_ruw": piek_ruw, "waarschuwingen": ["geen_stem"]}
    x = _zonder_gerommel(x, sr)
    rms, grootte, is_stem = _stemvensters(x, sr)
    if not is_stem.any():
        return {"audio": None, "duur": 0.0, "stem_db": None, "piek_ruw": piek_ruw, "waarschuwingen": ["geen_stem"]}
    eerste, laatste = np.flatnonzero(is_stem)[[0, -1]]
    van = max(0, eerste * grootte - int(MARGE_BEGIN * sr))
    tot = min(len(x), (laatste + 1) * grootte + int(MARGE_EIND * sr))
    stem_db = _db(np.sqrt(np.mean(rms[is_stem] ** 2)))
    x = x[van:tot]
    # Zachtjes in en uit, zodat er geen tik ontstaat waar het knipt.
    rand = min(int(0.005 * sr), len(x) // 2)
    if rand:
        helling = np.linspace(0.0, 1.0, rand, dtype=np.float32)
        x[:rand] *= helling
        x[-rand:] *= helling[::-1]
    piek = max(float(np.max(np.abs(x))), 1e-9)
    versterking_db = min(DOEL_DB - stem_db, PIEK_DB - _db(piek), MAX_VERSTERKING_DB)
    x = x * (10 ** (versterking_db / 20))
    if piek_ruw >= 0.985:
        waarschuwingen.append("te_hard")
    if stem_db < -40:
        waarschuwingen.append("te_zacht")
    duur = len(x) / sr
    if tekst:
        verwacht = max(0.6, len(tekst.split()) / WOORDEN_PER_SECONDE)
        if duur < verwacht * 0.45:
            waarschuwingen.append("te_kort")
        elif duur > verwacht * 2.5 + 1.5:
            waarschuwingen.append("te_lang")
    return {"audio": x.astype(np.float32), "duur": duur, "stem_db": stem_db, "piek_ruw": piek_ruw,
            "waarschuwingen": waarschuwingen}
