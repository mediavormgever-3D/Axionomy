# Demo H22: een hoekige en een verdeelde kubus naast elkaar: hetzelfde model, een andere bewerking.


def demo(d):
    hoekig = d.kubus(plek=(-2, 0, 1))
    glad = d.kubus(plek=(2, 0, 1), onderverdeling=6)
    d.verschijn(hoekig, 0.2)
    d.verschijn(glad, 0.6)
    d.knijp(glad, 1.6, duur=1.6, factor=0.8)
    d.draai(hoekig, 1.6, duur=2.4, graden=90)
