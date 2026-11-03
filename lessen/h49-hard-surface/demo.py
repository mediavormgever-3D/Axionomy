# Demo H49: een scherp blok krijgt zachte randjes en strakke vlakken.


def demo(d):
    blok = d.kubus(plek=(0, 0, 1))
    d.verschijn(blok, 0.2)
    d.modifier(blok, 1.5, 'BEVEL', width=0.12, segments=4, limit_method='ANGLE')
    d.modifier(blok, 3.0, 'WEIGHTED_NORMAL')
    d.draai(blok, 1.5, duur=4.5, graden=140)
    d.wacht(6.5)
