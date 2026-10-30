# Demo H26: een kubus op een vloer; het beeld draait er langzaam omheen.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.kijk_draai(0.8, 4.0, 45)
