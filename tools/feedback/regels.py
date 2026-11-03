# SPDX-License-Identifier: GPL-3.0-or-later
"""Kies de tip met vaste regels uit de ja/nee-antwoorden. Het model schrijft en kiest dan niets zelf."""


def kies_tip(soort, ja):
    """`ja` is een lijst met True/False per vraag, in de volgorde van vragen.json."""
    if soort == "robot":
        hoofd, lijf, armen, benen, vast, kleur, lijkt = ja
        if not lijkt:
            return 4
        if not (hoofd and lijf and armen and benen):
            return 0
        if not vast:
            return 2
        return 3 if kleur else 1
    if soort == "sneeuw":
        bollen, neus, hoed, lijkt = ja
        if not lijkt:
            return 3
        if not bollen:
            return 0
        return 2 if neus and hoed else 1
    if soort == "materiaal":
        goud, plastic, rubber, grijs = ja
        if grijs:
            return 0
        return 2 if goud and plastic and rubber else 1
    if soort == "huis":
        muren, dak, deur, ramen, lijkt = ja
        if not (lijkt and muren and dak):
            return 2
        return 1 if deur and ramen else 0
    if soort == "sfeer":
        return 1 if all(ja) else 0
    if soort == "textuur":
        return 1 if all(ja) else 0
    if soort == "schip":
        return 1 if all(ja) else 0
    raise ValueError(soort)
