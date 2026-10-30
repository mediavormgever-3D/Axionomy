# Demo H09: drie blokken verschijnen één voor één en vormen een torentje.


def demo(d):
    for i, z in enumerate((1, 3, 5)):
        blok = d.kubus(plek=(0, 0, z))
        d.verschijn(blok, 0.4 + 1.2 * i)
    d.aanzicht(4.0, 1.4, "voor")
