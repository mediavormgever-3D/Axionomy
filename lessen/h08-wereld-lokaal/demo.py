# Demo H08: een plank draait schuin; de wereldassen blijven, de plank heeft zijn eigen richting.

ROOD = (0.90, 0.25, 0.30, 1.0)
GROEN = (0.50, 0.80, 0.20, 1.0)


def demo(d):
    plank = d.plank(plek=(0, 0, 0.1), afmeting=(3, 0.5, 0.2))
    d.verschijn(plank, 0.2)
    d.lijn(0.8, 0.8, (0, 0, 0.01), (5, 0, 0.01), ROOD)
    d.lijn(1.4, 0.8, (0, 0, 0.01), (0, 5, 0.01), GROEN)
    d.draai(plank, 2.6, duur=1.6, graden=30)
    d.aanzicht(4.6, 1.2, "boven")
