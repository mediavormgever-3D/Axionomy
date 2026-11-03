# Demo H58: een gloeiende bol wordt steeds feller, alsof er een waas omheen komt.


def demo(d):
    d.weergave(0.0, "MATERIAL")
    bol = d.bol(plek=(0, 0, 1))
    d.materiaal(bol, kleur=(1.0, 0.55, 0.15), roughness=0.4)
    d.verschijn(bol, 0.2)
    d.invoer(bol, 1.2, 3.0, "Emission Strength", 8.0)
    d.kijk_draai(1.5, 4.5, 25)
    d.wacht(6.5)
