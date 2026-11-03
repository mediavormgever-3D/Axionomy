# Demo H47: een dunne lijn door een paar punten wordt een dikke buis.


def demo(d):
    lijn = d.curve([(-3, -1, 0.5), (-1, 1, 1.5), (1, -1, 2.5), (3, 1, 1)])
    d.verschijn(lijn, 0.2)
    d.dikte(lijn, 2.0, 2.0, 0.25)
    d.draai(lijn, 4.0, duur=2.2, graden=60)
    d.wacht(6.5)
