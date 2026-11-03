# Demo H54: een plat vlak zakt over een bol; de randen hangen naar beneden.


def demo(d):
    bol = d.bol(plek=(0, 0, 1))
    doek = d.kubus(plek=(0, 0, 3), onderverdeling=20)
    d.verschijn(bol, 0.2)
    d.verschijn(doek, 0.4)
    d.knijp(doek, 1.0, duur=0.2, factor=1.0)
    d.rek(doek, 0.8, duur=0.3, as_="Z", factor=0.05)
    d.schuif(doek, 1.2, 1.2, (0, 0, 2.1))
    d.buig(doek, 2.2, duur=2.8, graden=50)
    d.wacht(6.0)
