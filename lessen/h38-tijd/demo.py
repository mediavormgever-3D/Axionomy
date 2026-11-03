# Demo H38: dezelfde afstand, eerst langzaam en dan snel.


def demo(d):
    bal = d.bol(plek=(-4, 0, 1))
    d.verschijn(bal, 0.2)
    d.schuif(bal, 0.8, 3.0, (4, 0, 1), gelijkmatig=True)
    d.schuif(bal, 4.2, 0.8, (-4, 0, 1), gelijkmatig=True)
    d.wacht(6.5)
