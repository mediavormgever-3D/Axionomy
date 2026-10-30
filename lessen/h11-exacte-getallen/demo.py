# Demo H11: een kubus springt van punt naar punt, steeds precies op het grid.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.draai(kubus, 1.2, duur=1.0, graden=45)
    d.rek(kubus, 2.6, duur=1.2, as_="Z", factor=2.0)
    d.aanzicht(4.2, 1.2, "boven")
