# Demo H30: een bol gaat van dof naar glanzend, en daarna van plastic naar goud.


def demo(d):
    bol = d.bol(plek=(0, 0, 1))
    d.materiaal(bol, kleur=(0.8, 0.08, 0.05), roughness=0.9)
    d.weergave(0.1, 'MATERIAL')
    d.verschijn(bol, 0.2)
    d.invoer(bol, 1.2, 1.5, "Roughness", 0.05)
    d.kleur(bol, 3.5, 1.0, (1.0, 0.7, 0.25))
    d.invoer(bol, 3.5, 1.0, "Metallic", 1.0)
    d.invoer(bol, 3.5, 1.0, "Roughness", 0.2)
    d.kijk_draai(0.5, 6.0, 40)
    d.wacht(7.0)
