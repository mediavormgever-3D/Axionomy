# Demo H45: een gladde bol wordt met een kwast een gezichtje: neus, oogkassen.


def demo(d):
    klei = d.klei()
    d.verschijn(klei, 0.2)
    d.boetseer(klei, 1.2, 1.6, punt=(0.9, -1.2, 0.0), kracht=0.45, breedte=0.3)
    d.boetseer(klei, 3.0, 1.2, punt=(0.55, -1.2, 0.55), kracht=-0.18, breedte=0.25)
    d.boetseer(klei, 4.4, 1.2, punt=(1.25, -0.75, 0.55), kracht=-0.18, breedte=0.25)
    d.wacht(6.5)
