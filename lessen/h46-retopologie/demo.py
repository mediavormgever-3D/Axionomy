# Demo H46: dezelfde rots, eerst met tienduizenden vlakken en dan veel lichter.


def demo(d):
    rots = d.klei(plek=(0, 0, 1.6), onderverdeling=6, bobbels=True)
    d.verschijn(rots, 0.2)
    d.weergave(1.2, "WIREFRAME")
    d.modifier(rots, 3.0, 'DECIMATE', ratio=0.04)
    d.weergave(5.0, "SOLID")
    d.wacht(6.5)
