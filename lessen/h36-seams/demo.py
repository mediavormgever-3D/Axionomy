# Demo H36: een blik met een raster draait rond; de stem vertelt waar je zou knippen.


def demo(d):
    blik = d.cilinder(plek=(0, 0, 1))
    d.materiaal(blik, kleur=(0.8, 0.8, 0.8))
    d.weergave(0.1, 'MATERIAL')
    d.afbeelding(blik, 0.1, "raster")
    d.verschijn(blik, 0.2)
    d.draai(blik, 0.5, duur=6.0, graden=360)
    d.wacht(7.0)
