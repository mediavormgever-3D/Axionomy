# Demo H44: een buis buigt alsof er een bot in zit.


def demo(d):
    buis = d.kubus(plek=(0, 0, 2), onderverdeling=8)
    d.verschijn(buis, 0.2)
    d.rek(buis, 0.3, duur=0.1, as_="Z", factor=1.0)
    d.buig(buis, 1.0, duur=2.5, graden=90)
    d.buig(buis, 3.6, duur=2.5, graden=-90)
    d.wacht(6.5)
