# Demo H16: een kubus rekt, knijpt en buigt: de vorm verandert, het object blijft hetzelfde.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1), onderverdeling=4)
    d.verschijn(kubus, 0.2)
    d.rek(kubus, 1.2, duur=1.4, as_="Z", factor=1.8)
    d.buig(kubus, 3.0, duur=1.6, graden=45)
