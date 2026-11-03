# Demo H39: een kubus verplaatst, draait en groeit tegelijk.


def demo(d):
    kubus = d.kubus(plek=(-3, 0, 1))
    d.verschijn(kubus, 0.2)
    d.schuif(kubus, 0.8, 3.5, (3, 0, 1))
    d.draai(kubus, 0.8, duur=3.5, graden=180)
    d.knijp(kubus, 4.5, duur=1.5, factor=1.5)
    d.wacht(6.5)
