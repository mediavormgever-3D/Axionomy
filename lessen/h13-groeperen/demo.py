# Demo H13: een sneeuwpop van kubussen verschijnt, blok voor blok.


def demo(d):
    for i, (z, grootte) in enumerate(((1.0, 2.0), (2.6, 1.4), (3.7, 1.0))):
        blok = d.kubus(plek=(0, 0, z), grootte=grootte)
        d.verschijn(blok, 0.4 + 0.9 * i)
    d.aanzicht(3.2, 1.2, "voor")
