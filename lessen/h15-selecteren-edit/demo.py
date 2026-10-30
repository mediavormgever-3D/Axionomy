# Demo H15: een kubus draait rond, zodat je alle kanten ziet.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.draai(kubus, 1.0, duur=3.0, graden=180)
    d.aanzicht(4.2, 1.2, "voor")
