# Demo H06: een kubus schuift, draait en groeit, zoals met het gereedschap in de Toolbar.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.spring(kubus, 1.2, duur=1.0, hoogte=1.0)
    d.draai(kubus, 2.6, duur=1.4, graden=90)
    d.knijp(kubus, 4.4, duur=1.2, factor=1.6)
