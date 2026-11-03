# Demo H50: dezelfde kubus, een paar keer door een "recept": hoger, ronder, gladder.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1), onderverdeling=4)
    d.verschijn(kubus, 0.2)
    d.rek(kubus, 1.2, duur=1.2, as_="Z", factor=2.0)
    d.modifier(kubus, 2.8, 'SUBSURF', levels=3)
    d.draai(kubus, 2.8, duur=3.4, graden=120)
    d.wacht(6.5)
