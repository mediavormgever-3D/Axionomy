# Demo H33: twee bollen krijgen een procedurele texture: lava en marmer.


def demo(d):
    lava = d.bol(plek=(-1.6, 0, 1))
    d.materiaal(lava, kleur=(0.8, 0.8, 0.8), roughness=0.6)
    marmer = d.bol(plek=(1.6, 0, 1))
    d.materiaal(marmer, kleur=(0.8, 0.8, 0.8), roughness=0.15)
    d.weergave(0.1, 'MATERIAL')
    d.verschijn(lava, 0.2)
    d.verschijn(marmer, 0.5)
    d.ruis(lava, 1.8, kleuren=[(0.02, 0.01, 0.01), (1.0, 0.3, 0.02)], schaal=3.0)
    d.ruis(marmer, 3.2, kleuren=[(0.95, 0.95, 0.92), (0.45, 0.45, 0.5)], schaal=8.0)
    d.draai(lava, 0.5, duur=6.0, graden=120)
    d.draai(marmer, 0.5, duur=6.0, graden=-120)
    d.wacht(7.0)
