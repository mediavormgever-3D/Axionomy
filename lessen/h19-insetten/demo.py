# Demo H19: een kubus verschijnt en draait, zodat je straks de bovenkant ziet waar de holte komt.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.draai(kubus, 1.0, duur=2.0, graden=90)
    d.aanzicht(3.2, 1.2, "boven")
    d.aanzicht(5.0, 1.0, "schuin")
