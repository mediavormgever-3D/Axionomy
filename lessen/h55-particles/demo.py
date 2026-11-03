# Demo H55: kleine bolletjes springen de een na de ander uit het midden omhoog.


def demo(d):
    bron = d.bol(plek=(0, 0, 0.5))
    d.verschijn(bron, 0.1, duur=0.3)
    d.knijp(bron, 0.4, duur=0.2, factor=0.5)
    richtingen = [(-2, -1), (1, -2), (2, 1), (-1, 2), (-2, 1), (2, -1), (0, -2), (0, 2), (1, 1), (-1, -1)]
    for i, (x, y) in enumerate(richtingen):
        vonk = d.bol(plek=(0, 0, 1))
        d.verschijn(vonk, 0.6 + i * 0.35, duur=0.1)
        d.knijp(vonk, 0.7 + i * 0.35, duur=0.1, factor=0.2)
        d.schuif(vonk, 0.8 + i * 0.35, 1.3, (x, y, 0.3))
    d.wacht(6.0)
