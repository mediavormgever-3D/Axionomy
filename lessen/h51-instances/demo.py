# Demo H51: op een plaat verschijnt de ene kegel na de andere, op plekken die Blender kiest.


def demo(d):
    plekken = [(-3, -2), (-1, -3), (2, -3), (3, -1), (-2, 0), (0, -1), (2, 1), (-3, 2), (-1, 2), (1, 3), (3, 3), (0, 1)]
    for i, (x, y) in enumerate(plekken):
        boom = d.cilinder(plek=(x, y, 1))
        d.verschijn(boom, 0.4 + i * 0.35, duur=0.3)
        d.knijp(boom, 0.75 + i * 0.35, duur=0.2, factor=0.5)
    d.kijk_draai(1.0, 5.0, 25)
    d.wacht(6.5)
