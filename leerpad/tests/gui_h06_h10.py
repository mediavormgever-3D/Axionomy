# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H06–H10: Toolbar, draaipunt, Global/Local, Add-menu en Outliner.

Begint met de voortgang na H05. Waar de test een knop in de header of de Toolbar niet
betrouwbaar kan aanwijzen, zet hij de instelling direct (dat staat dan in de naam van de controle).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402


def obj(naam):
    return bpy.data.objects.get(naam)


def klik_object(naam):
    h.klik(*h.scherm(obj(naam).matrix_world.translation))
    yield 0.3


def gereedschap(naam):
    """Een gereedschap kiezen zoals een klik in de Toolbar doet (wm.tool_set_by_id)."""
    area, _, _ = h.viewport()
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area):
        bpy.ops.wm.tool_set_by_id(name=naam, space_type='VIEW_3D')


def toolbar_tools():
    from bl_ui.space_toolsystem_toolbar import VIEW3D_PT_tools_active
    area, _, _ = h.viewport()
    window = h.venster()
    ids = []
    with bpy.context.temp_override(window=window, screen=window.screen, area=area):
        for item in VIEW3D_PT_tools_active.tools_from_context(bpy.context, mode='OBJECT'):
            if item is None:
                continue
            ids += [t.idname for t in item] if type(item) is tuple else [item.idname]
    return ids


def menu_kies(naam):
    """Shift+A, de naam typen (het Add-menu zoekt dan) en Enter.

    Met pijltjes werkt niet betrouwbaar: Blender opent een menu met het laatst gekozen item
    onder de muis, dus het aantal stappen verschilt per keer (gemeten).
    """
    h.muis(*h.midden())
    h.druk('A', shift=True)
    yield 0.5
    yield from typ_tekst(naam.lower())
    yield 0.3
    h.druk('RET')
    yield 0.6


def outliner():
    for area in h.venster().screen.areas:
        if area.type == 'OUTLINER':
            return area, next(r for r in area.regions if r.type == 'WINDOW')
    return None, None


def rij(index):
    """Midden van de n-de regel in de Outliner (0 = Scene Collection)."""
    _, region = outliner()
    hoogte = 20 * bpy.context.preferences.system.dpi / 72
    return region.x + 90 * bpy.context.preferences.system.dpi / 72, region.y + region.height - (index + 0.5) * hoogte


def oogje(index):
    _, region = outliner()
    schaal = bpy.context.preferences.system.dpi / 72
    x, y = rij(index)
    return region.x + region.width - 38 * schaal, y  # het oogje; helemaal rechts staat het camera-icoon


def typ_tekst(tekst):
    for teken in tekst:
        x, y = h._laatste
        toets = teken.upper() if teken.isalpha() else {" ": "SPACE"}.get(teken, teken)
        h._event(toets, 'PRESS', x, y, unicode=teken)
        h._event(toets, 'RELEASE', x, y)
        yield 0.04


def hernoem(index, naam):
    """Hernoemen zoals een dubbelklik dat doet.

    Gesimuleerde klikken worden in Blender nooit een dubbelklik (wm_event_system.cc,
    WM_event_add_simulate: dubbelklik-detectie uit). Daarom roepen we dezelfde operator aan
    (outliner.item_rename) met de muis op de regel; de audit bewijst dat de dubbelklik open staat.
    """
    x, y = rij(index)
    h.muis(x, y)
    yield 0.2
    area, region = outliner()
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area, region=region):
        bpy.ops.outliner.item_rename('INVOKE_DEFAULT')
    yield 0.4
    h.schermafdruk(f"h10_hernoem_{naam}")
    h.druk('A', ctrl=True)  # alles selecteren in het tekstvak
    yield 0.05
    yield from typ_tekst(naam)
    h.druk('RET')
    yield 0.4


def outliner_namen():
    """Namen zoals de Outliner ze toont: alfabetisch onder de Scene Collection."""
    return sorted((o.name for o in h.venster().scene.objects), key=str.lower)


def h06():
    m = h.motor()
    h.check("Start in H06 met de demo", m.les["id"] == "h06-toolbar" and m.modus == "demo", m.modus)
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("move-tool", "h06-toolbar")
    _, _, space = h.viewport()
    h.check("Demo ▸ Move tool; Toolbar zichtbaar", ok and space.show_region_toolbar)
    h.audit("H06 move tool")
    h.check("Toolbar toont alleen Select Box en Move", toolbar_tools() == ["builtin.select_box", "builtin.move"], toolbar_tools())
    yield 0.5
    h.schermafdruk("h06_toolbar")
    gereedschap("builtin.move")
    ok = yield from h.wacht_op_stap("move-slepen")
    h.check("Move gekozen ▸ slepen", ok)
    yield from klik_object("Cube")
    c = Vector(h.scherm(obj("Cube").location))
    yield from h.sleep(c + Vector((60, -60)), c + Vector((360, -60)), knop='LEFTMOUSE')
    ok = yield from h.wacht_op_stap("rotate-tool")
    h.check("Slepen met Move ▸ Rotate", ok, tuple(round(v, 2) for v in obj("Cube").location))
    h.check("Toolbar toont nu ook Rotate", "builtin.rotate" in toolbar_tools())
    gereedschap("builtin.rotate")
    yield 0.2
    c = Vector(h.scherm(obj("Cube").location))
    h.muis(*(c + Vector((150, 0))))
    yield 0.1
    h._event('LEFTMOUSE', 'PRESS', *(c + Vector((150, 0))))
    yield 0.05
    for i in range(1, 13):
        hoek = math.radians(8 * i)
        h.muis(*(c + Vector((150 * math.cos(hoek), 150 * math.sin(hoek)))))
        yield 0.03
    h._event('LEFTMOUSE', 'RELEASE', *(c + Vector((0, 150))))
    ok = yield from h.wacht_op_stap("scale-tool")
    h.check("Draaien met Rotate ▸ Scale", ok)
    gereedschap("builtin.scale")
    yield 0.2
    c = Vector(h.scherm(obj("Cube").location))
    yield from h.sleep(c + Vector((120, 120)), c + Vector((260, 260)), knop='LEFTMOUSE')
    ok = yield from h.wacht_op_stap("eindopdracht", "h06-toolbar")
    h.check("Schalen met Scale ▸ Eindopdracht", ok, tuple(round(v, 2) for v in obj("Cube").scale))
    yield from klik_object("Cube")
    for toets, as_, getal in (("S", "X", "1.5"), ("S", "Y", "0.5"), ("S", "Z", "0.5"),
                              ("G", "X", "3"), ("G", "Y", "1"), ("G", "Z", "0.5")):
        yield from h.g_typ(toets, as_, getal)
    ok = yield from h.wacht_op_stap("terugblik", "h06-toolbar")
    h.check("Blok in het vak ▸ Terugblik", ok, (tuple(round(v, 2) for v in obj("Cube").location), tuple(round(v, 2) for v in obj("Cube").scale)))
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h07-draaipunt", 15)
    h.check("H06 klaar ▸ H07", ok)



def h07():
    m = h.motor()
    _, _, space = h.viewport()
    werkruimte = h.venster().workspace
    h.check("Nieuw hoofdstuk begint met Select Box", werkruimte.tools.from_space_view3d_mode('OBJECT').idname == "builtin.select_box")
    yield 3.0
    h.schermafdruk("h07_00_demo")
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("origin", "h07-draaipunt")
    h.check("Demo ▸ Origin", ok)
    yield from klik_object("Door")
    ok = yield from h.wacht_op_stap("draaien-om-origin")
    h.check("Deur geselecteerd ▸ draaien om de origin", ok)
    yield from h.g_typ('R', 'Z', "45")
    ok = yield from h.wacht_op_stap("cursor")
    h.check("R Z 45 ▸ 3D Cursor", ok)
    h.audit("H07 cursor")
    h.check("3D Cursor zichtbaar", space.overlay.show_cursor)
    h.toets('RIGHTMOUSE', shift=True, plek=h.scherm(Vector((0.2, -0.05, 1.5))))
    ok = yield from h.wacht_op_stap("pivot")
    cursor = bpy.context.scene.cursor.location
    h.check("Shift + rechtsklik zet de 3D Cursor ▸ Pivot", ok, tuple(round(v, 2) for v in cursor))
    h.check("Header met Pivot Point zichtbaar", space.show_region_header and "pivot" in m.interface.header)
    yield 0.5
    h.schermafdruk("h07_header")
    bpy.context.scene.tool_settings.transform_pivot_point = 'CURSOR'
    ok = yield from h.wacht_op_stap("eindopdracht", "h07-draaipunt")
    h.check("Pivot Point = 3D Cursor (direct gezet) ▸ Eindopdracht", ok)
    h.check("Verse deur, Pivot Point blijft op 3D Cursor",
            bpy.context.scene.tool_settings.transform_pivot_point == 'CURSOR' and obj("Door").rotation_euler.z == 0)
    yield 0.8
    h.schermafdruk("h07_eindopdracht")
    h.toets('RIGHTMOUSE', shift=True, plek=h.scherm(Vector((-0.47, -0.05, 1.0))))
    yield 0.3
    yield from klik_object("Door")
    yield from h.g_typ('R', 'Z', "90")
    ok = yield from h.wacht_op_stap("terugblik", "h07-draaipunt")
    scharnier = obj("Door").matrix_world @ Vector((-0.5, 0, 0))
    h.check("Deur scharniert om de linkerrand ▸ Terugblik", ok,
            f"cursor {tuple(round(v, 2) for v in bpy.context.scene.cursor.location)}, scharnier {tuple(round(v, 2) for v in scharnier)}")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h08-wereld-lokaal", 15)
    h.check("H07 klaar ▸ H08; Pivot Point terug op Median Point", ok
            and bpy.context.scene.tool_settings.transform_pivot_point == 'MEDIAN_POINT')



def h08():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("globaal", "h08-wereld-lokaal")
    h.check("Demo ▸ Globaal", ok)
    yield from klik_object("Plank")
    yield from h.g_typ('G', 'X', "1")
    ok = yield from h.wacht_op_stap("orientatie")
    h.check("G X 1 ▸ Oriëntatie", ok)
    h.check("Header toont Orientation én Pivot", m.interface.header == {"pivot", "orientatie"})
    bpy.context.scene.transform_orientation_slots[0].type = 'LOCAL'
    ok = yield from h.wacht_op_stap("lokaal")
    h.check("Local (direct gezet) ▸ Lokaal slepen", ok)

    def sleep_lokaal(meters):
        plank = obj("Plank")
        begin = plank.location.copy()
        as_ = (plank.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
        p0, p1 = Vector(h.scherm(begin)), Vector(h.scherm(begin + as_))
        richting = (p1 - p0).normalized()
        grootte = bpy.context.preferences.view.gizmo_size * bpy.context.preferences.system.dpi / 72
        for f in (0.45, 0.35, 0.6):
            start = p0 + richting * grootte * f
            h.muis(*start)
            yield 0.15
            h._event('LEFTMOUSE', 'PRESS', *start)
            yield 0.05
            for i in range(1, 6):
                h.muis(*(start + richting * 12 * i))
                yield 0.03
            # Op een drukke pc kan de gizmo trager reageren: wacht even in plaats van meteen op te geven.
            yield from h.wacht_tot(lambda: h.venster().modal_operators, 1.5)
            if h.venster().modal_operators:
                yield from h.typ(meters)
                h._event('LEFTMOUSE', 'RELEASE', *(start + richting * 60))
                yield 0.4
                return f
            h._event('LEFTMOUSE', 'RELEASE', *(start + richting * 60))
            yield 0.3
        return None

    f = yield from sleep_lokaal("1.5")
    ok = yield from h.wacht_op_stap("eindopdracht", "h08-wereld-lokaal")
    h.check("Rode pijl in Local (getypt: 1.5) ▸ Eindopdracht", ok, f"pijl op {f}, plek {tuple(round(v, 2) for v in obj('Plank').location)}")
    yield from klik_object("Plank")
    f = yield from sleep_lokaal("4")
    ok = yield from h.wacht_op_stap("terugblik", "h08-wereld-lokaal")
    h.check("Plank 4 m in zijn eigen richting ▸ Terugblik", ok, tuple(round(v, 2) for v in obj("Plank").location))
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h09-meer-vormen", 15)
    h.check("H08 klaar ▸ H09; oriëntatie terug op Global", ok and bpy.context.scene.transform_orientation_slots[0].type == 'GLOBAL')



def h09():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("add-menu", "h09-meer-vormen")
    h.check("Demo ▸ Add-menu", ok)
    h.audit("H09 add-menu")
    yield from menu_kies("UV Sphere")
    ok = yield from h.wacht_op_stap("op-de-cursor")
    h.check("Shift+A, UV Sphere ▸ Op de cursor", ok, [o.name for o in h.venster().scene.objects])
    h.toets('RIGHTMOUSE', shift=True, plek=h.scherm(Vector((0, 0, 0.99))))
    yield 0.3
    yield from menu_kies("Cone")
    ok = yield from h.wacht_op_stap("dupliceren")
    kegel = obj("Cone")
    h.check("Cone op de 3D Cursor (bovenkant kubus) ▸ Dupliceren", ok and kegel is not None and (kegel.location - Vector((0, 0, 1))).length < 0.3,
            tuple(round(v, 2) for v in kegel.location) if kegel else None)
    yield from klik_object("Cube")
    h.muis(*h.midden())
    h.druk('D', shift=True)
    yield 0.2
    h.muis(h.midden()[0] + 150, h.midden()[1])
    yield 0.2
    h.klik(h.midden()[0] + 150, h.midden()[1])
    ok = yield from h.wacht_op_stap("verwijderen")
    h.check("Shift+D ▸ Verwijderen", ok, [o.name for o in h.venster().scene.objects])
    yield from klik_object("Cone")
    h.muis(*h.midden())
    h.druk('X')
    yield 0.4
    h.druk('RET')
    yield 0.4
    if obj("Cone") is not None:  # bevestigen ging niet met Enter: dan de Delete-toets
        h.druk('ESC')
        yield 0.2
        h.druk('DEL')
    ok = yield from h.wacht_op_stap("eindopdracht", "h09-meer-vormen")
    h.check("Verwijderd ▸ Eindopdracht", ok, [o.name for o in h.venster().scene.objects])
    yield from menu_kies("Cube")
    yield from h.g_typ('G', 'Z', "4")
    ok = yield from h.wacht_op_stap("terugblik", "h09-meer-vormen")
    h.check("Toren tot 5 m ▸ Terugblik", ok, [(o.name, round(o.location.z, 1)) for o in h.venster().scene.objects])
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h10-outliner", 15)
    h.check("H09 klaar ▸ H10", ok)



def h10():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("outliner", "h10-outliner")
    area, region = outliner()
    h.check("Demo ▸ Outliner rechts in beeld, zonder header", ok and area is not None
            and not area.spaces.active.show_region_header and area.x > h.viewport()[0].x)
    h.audit("H10 outliner")
    yield 0.6
    h.schermafdruk("h10_outliner")
    namen = outliner_namen()
    h.klik(*rij(1 + namen.index("Cylinder")))
    ok = yield from h.wacht_op_stap("hernoemen")
    h.check("Klik op Cylinder in de lijst ▸ Hernoemen", ok, [o.name for o in h.venster().scene.objects if o.select_get()])
    yield from hernoem(1 + outliner_namen().index("Cube"), "Doos")
    ok = yield from h.wacht_op_stap("verbergen")
    h.check("Hernoemen (operator, zie hernoem()) en Doos typen ▸ Verbergen", ok, outliner_namen())
    h.klik(*oogje(1 + outliner_namen().index("Sphere")))
    ok = yield from h.wacht_op_stap("eindopdracht", "h10-outliner")
    h.check("Oogje achter Sphere ▸ Eindopdracht", ok, obj("Sphere").hide_get() if obj("Sphere") else None)
    yield from hernoem(1 + outliner_namen().index("Sphere"), "Bal")
    yield from hernoem(1 + outliner_namen().index("Cylinder"), "Paal")
    for naam, verborgen in (("Bal", False), ("Doos", True)):
        for _ in range(2):  # een klik op een oogje komt soms niet aan (zie verslag); dan nog een keer
            h.muis(*oogje(1 + outliner_namen().index(naam)))
            yield 0.3
            h.klik(*oogje(1 + outliner_namen().index(naam)))
            yield 0.6
            if obj(naam).hide_get() == verborgen:
                break
    h.schermafdruk("h10_eindopdracht")
    ok = yield from h.wacht_op_stap("terugblik", "h10-outliner")
    h.check("Bal, Paal, Doos verborgen ▸ Terugblik", ok,
            [(o.name, o.hide_get()) for o in h.venster().scene.objects])
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 10, 15)
    h.check("H10 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*.png"))
    h.check("Voortgangskaarten tot en met H10", any("H10" in k for k in kaarten), kaarten)


HOOFDSTUKKEN = {"h06-toolbar": h06, "h07-draaipunt": h07, "h08-wereld-lokaal": h08,
                "h09-meer-vormen": h09, "h10-outliner": h10}


def test():
    """Begint bij het hoofdstuk uit de voortgang (bijv. voortgang_na_h05.json) en speelt door tot H10."""
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    begonnen = False
    for les_id, hoofdstuk in HOOFDSTUKKEN.items():
        begonnen = begonnen or m.les["id"] == les_id
        if begonnen:
            yield from hoofdstuk()


h.draai(test)
