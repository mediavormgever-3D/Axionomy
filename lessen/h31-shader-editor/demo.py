# Demo H31: een blauwe bol verandert van kleur en gaat daarna gloeien.


def demo(d):
    bol = d.bol(plek=(0, 0, 1))
    d.materiaal(bol, kleur=(0.1, 0.3, 0.8), roughness=0.3)
    d.weergave(0.1, 'MATERIAL')
    d.verschijn(bol, 0.2)
    d.kleur(bol, 1.2, 1.0, (0.9, 0.35, 0.05))
    d.kleur(bol, 2.6, 0.1, (1.0, 0.45, 0.1), invoer="Emission Color")
    d.invoer(bol, 2.7, 2.0, "Emission Strength", 6.0)
    d.spring(bol, 3.0, duur=1.0, hoogte=1.0)
    d.wacht(6.5)
