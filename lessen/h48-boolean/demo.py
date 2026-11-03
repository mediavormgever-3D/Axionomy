# Demo H48: een cilinder boort een gat in een blok en verdwijnt dan.


def demo(d):
    blok = d.kubus(plek=(0, 0, 1))
    mes = d.cilinder(plek=(0, 0, 1))
    d.verschijn(blok, 0.2)
    d.verschijn(mes, 1.0)
    d.rek(mes, 1.6, duur=0.6, as_="Z", factor=1.6)
    d.modifier(blok, 3.0, 'BOOLEAN', object=mes)
    d.knijp(mes, 2.2, duur=0.6, factor=0.5)
    d.verberg(mes, 3.6)
    d.draai(blok, 3.6, duur=2.6, graden=120)
    d.wacht(6.5)
