# Demo H35: een uitgerekt patroon op een plank; het beeld draait er even omheen.


def demo(d):
    plank = d.plank(plek=(0, 0, 1), afmeting=(5.0, 1.5, 0.3))
    d.materiaal(plank, kleur=(0.8, 0.8, 0.8))
    d.weergave(0.1, 'MATERIAL')
    d.afbeelding(plank, 0.1, "raster")
    d.verschijn(plank, 0.2)
    d.kijk_draai(0.8, 5.0, 50)
    d.wacht(6.5)
