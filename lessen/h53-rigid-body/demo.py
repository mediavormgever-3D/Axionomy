# Demo H53: blokken vallen op elkaar, zonder dat iemand keyframes zet.


def demo(d):
    onder = d.kubus(plek=(0, 0, 1))
    boven = d.kubus(plek=(0.4, 0, 6))
    d.verschijn(onder, 0.2)
    d.verschijn(boven, 0.4)
    d.schuif(boven, 1.4, 0.8, (0.4, 0, 3))
    d.kantel(boven, 2.2, duur=1.0, graden=70, as_="Y")
    d.schuif(boven, 2.2, 1.0, (2.4, 0, 1))
    d.wacht(6.0)
