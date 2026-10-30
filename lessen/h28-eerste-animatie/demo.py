# Demo H28: een bal stuitert van links naar rechts over de vloer.


def demo(d):
    bal = d.kubus(plek=(-4, 0, 1), onderverdeling=6)
    d.verschijn(bal, 0.2)
    d.schuif(bal, 0.8, duur=4.0, naar=(4, 0, 1))
    for i in range(3):
        d.spring(bal, 0.8 + 1.33 * i, duur=1.3, hoogte=2.0)
