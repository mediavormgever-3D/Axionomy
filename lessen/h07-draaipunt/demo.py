# Demo H07: een deur verschijnt en zwaait open om zijn scharnier aan de linkerkant.


def demo(d):
    deur = d.plank(plek=(0, 0, 1), afmeting=(1, 0.1, 2))
    d.verschijn(deur, 0.2)
    d.draai_om(deur, 1.4, duur=2.0, graden=90, punt=(-0.5, 0, 1))
    d.draai_om(deur, 4.0, duur=1.6, graden=-90, punt=(-0.5, 0, 1))
