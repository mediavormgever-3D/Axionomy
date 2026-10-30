# Demo H18: een kubus met veel lijnen buigt soepel; zonder lijnen kan dat niet.


def demo(d):
    glad = d.kubus(plek=(-2, 0, 1), onderverdeling=0)
    vol = d.kubus(plek=(2, 0, 1), onderverdeling=6)
    d.verschijn(glad, 0.2)
    d.verschijn(vol, 0.6)
    d.buig(glad, 1.6, duur=2.0, graden=70)
    d.buig(vol, 1.6, duur=2.0, graden=70)
