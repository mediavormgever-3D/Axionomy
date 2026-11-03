# Demo H41: een bal stuitert en wordt plat op de grond.


def demo(d):
    bal = d.bol(plek=(-3, 0, 1))
    d.verschijn(bal, 0.2)
    d.schuif(bal, 0.8, 4.0, (3, 0, 1), gelijkmatig=True)
    for i in range(4):
        d.spring(bal, 0.8 + i, duur=1.0, hoogte=3.0 - 0.6 * i)
    d.wacht(6.0)
