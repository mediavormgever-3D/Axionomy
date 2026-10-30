# Demo H23: twee kubussen bewegen als spiegelbeelden uit elkaar, aan weerszijden van een spiegellijn.


def demo(d):
    d.lijn(0.4, 0.8, (0, -4, 0.01), (0, 4, 0.01), (0.9, 0.9, 0.9, 1.0))
    links = d.kubus(plek=(0, 0, 1))
    rechts = d.kubus(plek=(0, 0, 1))
    d.verschijn(links, 0.4)
    d.verschijn(rechts, 0.4)
    d.schuif(links, 1.4, duur=1.6, naar=(-2.5, 0, 1))
    d.schuif(rechts, 1.4, duur=1.6, naar=(2.5, 0, 1))
    d.spring(links, 3.4, duur=0.8, hoogte=1.0)
    d.spring(rechts, 3.4, duur=0.8, hoogte=1.0)
