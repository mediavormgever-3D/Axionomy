# Demo H02: een kubus verschijnt, draait, springt, krimpt en buigt.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1), onderverdeling=8)
    d.verschijn(kubus, 0.3)
    d.draai(kubus, 1.2, duur=1.5)
    d.spring(kubus, 3.0, duur=0.8, hoogte=1.5)
    d.knijp(kubus, 4.2, duur=1.0, factor=0.5)
    d.buig(kubus, 5.6, duur=1.6, graden=90)
