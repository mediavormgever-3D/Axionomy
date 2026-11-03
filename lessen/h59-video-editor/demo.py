# Demo H59: blokken schuiven naast elkaar, zoals clips op een tijdlijn.


def demo(d):
    d.aanzicht(0.0, 0.5, "FRONT")
    plekken = [(-4, 0, 1), (-1.5, 0, 1), (1, 0, 1), (3.5, 0, 1)]
    for i, plek in enumerate(plekken):
        clip = d.plank(plek=(plek[0], 0, 5), afmeting=(2.2, 0.4, 1.0))
        d.verschijn(clip, 0.5 + i * 0.8, duur=0.3)
        d.schuif(clip, 0.8 + i * 0.8, 0.5, plek)
    d.wacht(6.0)
