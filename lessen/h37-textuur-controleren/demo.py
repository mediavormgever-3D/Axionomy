# Demo H37: een kubus met een raster, die daarna een houten kist wordt.


def demo(d):
    kist = d.kubus(plek=(0, 0, 1))
    d.materiaal(kist, kleur=(0.8, 0.8, 0.8))
    d.weergave(0.1, 'MATERIAL')
    d.afbeelding(kist, 0.1, "raster")
    d.verschijn(kist, 0.2)
    d.draai(kist, 0.5, duur=6.0, graden=120)
    d.wacht(6.5)
