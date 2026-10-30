# Demo H14: een kubus met veel onderdelen buigt en knijpt: elke vorm is een verzameling punten.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1), onderverdeling=4)
    d.verschijn(kubus, 0.2)
    d.buig(kubus, 1.4, duur=1.6, graden=60)
    d.knijp(kubus, 3.4, duur=1.2, factor=0.6)
