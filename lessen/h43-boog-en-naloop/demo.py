# Demo H43: een bal vliegt in een boog.


def demo(d):
    bal = d.bol(plek=(-4, 0, 1))
    d.verschijn(bal, 0.2)
    d.schuif(bal, 1.0, 2.0, (4, 0, 1), gelijkmatig=True)
    d.spring(bal, 1.0, duur=2.0, hoogte=4.0)
    d.schuif(bal, 3.5, 2.0, (-4, 0, 1), gelijkmatig=True)
    d.spring(bal, 3.5, duur=2.0, hoogte=2.5)
    d.wacht(6.5)
