# Demo H60: een voorwerp verlaat Blender: het draait en zweeft weg.


def demo(d):
    kubus = d.kubus(plek=(0, 0, 1))
    d.verschijn(kubus, 0.2)
    d.draai(kubus, 1.0, duur=3.0, graden=360)
    d.schuif(kubus, 3.5, 2.0, (0, 0, 7))
    d.wacht(6.0)
