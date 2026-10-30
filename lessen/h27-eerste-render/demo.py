# Demo H27: een bol op een vloer, het beeld zakt naar het camerastandpunt.


def demo(d):
    bol = d.kubus(plek=(0, 0, 1), onderverdeling=6)
    d.verschijn(bol, 0.2)
    d.aanzicht(1.0, 2.0, "schuin")
