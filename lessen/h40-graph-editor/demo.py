# Demo H40: twee ballen over dezelfde afstand: gelijkmatig en met optrekken en afremmen.


def demo(d):
    robot = d.bol(plek=(-5, -2, 1))
    auto = d.bol(plek=(-5, 2, 1))
    d.verschijn(robot, 0.2)
    d.verschijn(auto, 0.2)
    d.schuif(robot, 1.0, 3.0, (5, -2, 1), gelijkmatig=True)
    d.schuif(auto, 1.0, 3.0, (5, 2, 1))
    d.schuif(robot, 4.5, 2.0, (-5, -2, 1), gelijkmatig=True)
    d.schuif(auto, 4.5, 2.0, (-5, 2, 1))
    d.wacht(7.0)
