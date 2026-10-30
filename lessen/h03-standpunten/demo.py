# Demo H03: een kubus verschijnt en het beeld springt naar voor-, zij- en bovenaanzicht.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.aanzicht(1.2, 1.2, "voor")
    d.aanzicht(3.4, 1.2, "zij")
    d.aanzicht(5.6, 1.2, "boven")
    d.aanzicht(7.8, 1.0, "schuin")
