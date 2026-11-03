# Demo H34: een doos klapt open tot een plat kruis, net als een UV-map.


def demo(d):
    d.decor = set()
    s = 2.0  # zijde van de doos
    delen = {
        "bodem": ((0, 0, 0.0), (s, s, 0.02), (0.75, 0.75, 0.78)),
        "voor": ((0, -s / 2, s / 2), (s, 0.02, s), (0.8, 0.25, 0.2)),
        "achter": ((0, s / 2, s / 2), (s, 0.02, s), (0.2, 0.45, 0.85)),
        "links": ((-s / 2, 0, s / 2), (0.02, s, s), (0.25, 0.65, 0.3)),
        "rechts": ((s / 2, 0, s / 2), (0.02, s, s), (0.9, 0.7, 0.15)),
        "deksel": ((0, 0, s), (s, s, 0.02), (0.6, 0.3, 0.7)),
    }
    namen = {}
    for naam, (plek, afmeting, kleur) in delen.items():
        namen[naam] = d.plank(plek=plek, afmeting=afmeting)
        d.materiaal(namen[naam], kleur=kleur)
        d.verschijn(namen[naam], 0.2, duur=0.4)
    d.weergave(0.1, 'MATERIAL')
    d.kijk_draai(0.3, 1.5, 30)
    # Eerst het deksel open (scharniert aan de achterkant), dan de zijkanten plat.
    d.klap(namen["deksel"], 1.5, 0.9, 90, (0, s / 2, s), "X")
    d.klap(namen["voor"], 2.6, 0.9, -90, (0, -s / 2, 0), "X")
    d.klap(namen["links"], 3.0, 0.9, 90, (-s / 2, 0, 0), "Y")
    d.klap(namen["rechts"], 3.4, 0.9, -90, (s / 2, 0, 0), "Y")
    d.klap(namen["achter"], 3.8, 0.9, 90, (0, s / 2, 0), "X")
    d.klap(namen["deksel"], 3.8, 0.9, 90, (0, s / 2, 0), "X")
    d.aanzicht(4.8, 1.2, "boven")
    d.wacht(7.5)
