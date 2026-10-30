# Demo H12: een planeet draait om de zon, en de maan draait mee.


def demo(d):
    zon = d.kubus(plek=(0, 0, 1.5))
    d.verschijn(zon, 0.2)
    planeet = d.kubus(plek=(4, 0, 1))
    d.verschijn(planeet, 0.8, duur=0.5)
    maan = d.kubus(plek=(5.2, 0, 1))
    d.verschijn(maan, 1.3, duur=0.4)
    d.draai_om(planeet, 2.2, duur=3.0, graden=120, punt=(0, 0, 1))
    d.draai_om(maan, 2.2, duur=3.0, graden=120, punt=(0, 0, 1))
    d.aanzicht(2.2, 1.2, "boven")
