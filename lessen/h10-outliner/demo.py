# Demo H10: steeds meer vormen verschijnen, tot het een drukke scene is.


def demo(d):
    plekken = [(-3, 0, 1), (0, 0, 1), (3, 0, 1), (-1.5, 3, 1), (1.5, 3, 1), (0, -3, 1)]
    for i, plek in enumerate(plekken):
        blok = d.kubus(plek=plek)
        d.verschijn(blok, 0.3 + 0.6 * i)
