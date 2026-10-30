# Demo H32: een grijze kubus wordt een houten kist, een grijze plaat een tegelvloer.


def demo(d):
    d.decor = set()  # eigen vloer, die een texture krijgt
    vloer =d.plank(plek=(0, 0, -0.05), afmeting=(8.0, 8.0, 0.1))
    d.materiaal(vloer, kleur=(0.6, 0.6, 0.6))
    kist = d.kubus(plek=(0, 0, 1))
    d.materiaal(kist, kleur=(0.8, 0.8, 0.8))
    d.weergave(0.1, 'MATERIAL')
    d.verschijn(vloer, 0.2)
    d.verschijn(kist, 0.5)
    d.afbeelding(kist, 2.0, "hout.png")
    d.afbeelding(vloer, 3.5, "tegels.png")
    d.draai(kist, 0.5, duur=6.0, graden=90)
    d.wacht(7.0)
