# Demo H17: een kubus groeit omhoog, als een telescoop die uitschuift.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.rek(kubus, 1.0, duur=2.4, as_="Z", factor=2.5)
    d.aanzicht(3.8, 1.2, "voor")
