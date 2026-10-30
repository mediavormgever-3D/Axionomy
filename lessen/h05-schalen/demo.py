# Demo H05: een kubus verschijnt, rekt uit in de hoogte en de breedte, en krimpt.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.rek(kubus, 1.2, duur=1.4, as_="Z", factor=2.2)
    d.rek(kubus, 3.0, duur=1.4, as_="X", factor=2.5)
    d.knijp(kubus, 4.8, duur=1.2, factor=0.4)
