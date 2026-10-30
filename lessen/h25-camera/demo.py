# Demo H25: een kubus verschijnt en het beeld draait langzaam, zoals een camera die rondloopt.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.kijk_draai(0.8, 4.0, -90)
