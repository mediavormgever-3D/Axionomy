# Demo H29: dezelfde bol krijgt na elkaar verschillende kleuren.


def demo(d):
    bol = d.bol(plek=(0, 0, 1))
    d.materiaal(bol, kleur=(0.8, 0.8, 0.8))
    d.weergave(0.1, 'MATERIAL')
    d.verschijn(bol, 0.2)
    d.kleur(bol, 1.2, 1.0, (0.8, 0.05, 0.05))
    d.kleur(bol, 3.0, 1.0, (0.05, 0.2, 0.8))
    d.kleur(bol, 4.8, 1.0, (0.1, 0.6, 0.1))
    d.draai(bol, 0.2, duur=6.5, graden=180)
    d.wacht(7.0)
