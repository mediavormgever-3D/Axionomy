# Demo H57: een gouden bol die de wereld om zich heen weerspiegelt.


def demo(d):
    d.weergave(0.0, "MATERIAL")
    bol = d.bol(plek=(0, 0, 1))
    d.materiaal(bol, kleur=(0.9, 0.7, 0.3), metallic=1.0, roughness=0.12)
    d.verschijn(bol, 0.2)
    d.kijk_draai(1.0, 5.0, 40)
    d.wacht(6.5)
