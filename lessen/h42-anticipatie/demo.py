# Demo H42: eerst door de knieën, dan de sprong.


def demo(d):
    vorm = d.kubus(plek=(0, 0, 1))
    d.verschijn(vorm, 0.2)
    d.rek(vorm, 1.0, duur=1.0, as_="Z", factor=0.5)
    d.spring(vorm, 2.0, duur=1.0, hoogte=3.0)
    d.rek(vorm, 3.5, duur=0.8, as_="Z", factor=0.7)
    d.wacht(6.0)
