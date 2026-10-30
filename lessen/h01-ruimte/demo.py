# Demo H01: de lege ruimte; het beeld draait langzaam en de drie assen groeien uit het midden.

ROOD = (0.90, 0.25, 0.30, 1.0)
GROEN = (0.50, 0.80, 0.20, 1.0)
BLAUW = (0.25, 0.50, 0.95, 1.0)


def demo(d):
    d.kijk_draai(0.0, 9.0, 70)
    d.lijn(1.5, 1.2, (0, 0, 0), (6, 0, 0), ROOD)
    d.lijn(2.8, 1.2, (0, 0, 0), (0, 6, 0), GROEN)
    d.lijn(4.1, 1.2, (0, 0, 0), (0, 0, 4), BLAUW)
