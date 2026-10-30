# Demo H04: een pijl verschijnt, draait een rondje en kantelt omhoog.


def demo(d):
    pijl = d.pijl(plek=(0, 0, 1))
    d.verschijn(pijl, 0.2)
    d.draai(pijl, 1.2, duur=2.0, graden=360)
    d.kantel(pijl, 3.8, duur=1.2, graden=-45, as_="X")
