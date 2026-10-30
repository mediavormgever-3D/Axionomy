# Demo H24: een bol en een kubus verschijnen en het beeld draait er langzaam omheen.


def demo(d):
    kubus = d.kubus(plek=(-1.5, 0, 1))
    bol = d.kubus(plek=(1.5, 0, 1), onderverdeling=6)
    d.verschijn(kubus, 0.2)
    d.verschijn(bol, 0.6)
    d.kijk_draai(1.0, 4.0, 60)
