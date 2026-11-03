# Demo H52: twee gelijke bollen; de rechter krijgt reliëf alleen door het licht.


def demo(d):
    d.weergave(0.0, "MATERIAL")
    links = d.bol(plek=(-1.6, 0, 1))
    rechts = d.bol(plek=(1.6, 0, 1))
    d.materiaal(links, kleur=(0.7, 0.3, 0.2), roughness=0.3)
    d.materiaal(rechts, kleur=(0.7, 0.3, 0.2), roughness=0.3)
    d.verschijn(links, 0.2)
    d.verschijn(rechts, 0.2)
    d.relief(rechts, 2.2)
    d.kijk_draai(2.5, 3.5, 25)
    d.wacht(6.5)
