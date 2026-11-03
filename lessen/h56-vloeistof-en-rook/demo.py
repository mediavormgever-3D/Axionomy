# Demo H56: blokjes stijgen op en waaieren uit, zoals rook in een rooster.


def demo(d):
    plekken = [(0, 0, 1), (-1, 0, 2), (1, 0, 2), (0, -1, 3), (0, 1, 3), (-1.5, -1, 4), (1.5, 1, 4), (-0.5, 1, 5), (0.5, -1, 5), (0, 0, 6)]
    for i, plek in enumerate(plekken):
        blokje = d.bol(plek=(0, 0, 1))
        d.verschijn(blokje, 0.4 + i * 0.35, duur=0.2)
        d.knijp(blokje, 0.5 + i * 0.35, duur=0.1, factor=0.5)
        d.schuif(blokje, 0.6 + i * 0.35, 2.2, plek)
    d.wacht(6.0)
