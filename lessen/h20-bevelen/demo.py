# Demo H20: een scherpe en een ronde kubus naast elkaar, die langzaam draaien.


def demo(d):
    scherp = d.kubus(plek=(-2, 0, 1))
    rond = d.kubus(plek=(2, 0, 1), onderverdeling=3)
    d.verschijn(scherp, 0.2)
    d.verschijn(rond, 0.6)
    d.draai(scherp, 1.2, duur=3.0, graden=90)
    d.draai(rond, 1.2, duur=3.0, graden=90)
