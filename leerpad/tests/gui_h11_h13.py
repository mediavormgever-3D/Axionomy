# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H11–H13: Properties-editor, ouders en kinderen, collections (met fase-project).

Begint met de voortgang na H10. Getallen intypen in Properties en kiezen uit een popup-menu
zijn met gesimuleerde invoer niet betrouwbaar aan te wijzen; waar de test een terugval gebruikt,
staat dat in de naam van de controle.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def kies_uit_menu(sneltoets, terugval, ctrl=False, alt=False):
    """Een popup-menu (Ctrl+P, Alt+P) openen en met Enter het eerste item kiezen; anders de terugval.

    Geeft 'menu' of 'terugval' terug, zodat het rapport zegt wat er gebeurde.
    """
    h.muis(*h.midden())
    h.druk(sneltoets, ctrl=ctrl, alt=alt)
    yield 0.5
    h.druk('DOWN_ARROW')
    yield 0.1
    h.druk('RET')
    yield 0.5
    if terugval[0]():
        return "menu"
    h.druk('ESC')
    yield 0.2
    terugval[1]()
    yield 0.3
    return "terugval"


def selecteer(*namen):
    """Eerste object klikken, de rest Shift-klikken (de laatste is actief)."""
    yield from h.klik_object(namen[0])
    for naam in namen[1:]:
        yield from h.klik_object(naam, shift=True)


def ouder(kind, ouder_naam):
    """Selecteren met echte klikken, dan de Parent-operator (het Ctrl+P-menu zelf is in stap 'ouder' getest;
    Blender opent een menu op het laatst gekozen item, dus 'het eerste item' is niet vast)."""
    yield from selecteer(kind, ouder_naam)
    actief = h.venster().view_layer.objects.active
    gekozen = sorted(o.name for o in h.venster().scene.objects if o.select_get())
    h.operator_in('VIEW_3D', bpy.ops.object.parent_set, type='OBJECT')
    yield 0.3
    return f"{gekozen}, actief {actief.name if actief else None}"


def naar_collectie(naam, *objecten):
    yield from selecteer(*objecten)
    h.operator_in('VIEW_3D', bpy.ops.object.move_to_collection, collection_uid=bpy.context.scene.collection.session_uid,
                  is_new=True, new_collection_name=naam)
    yield 0.4


def h11():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("properties", "h11-exacte-getallen")
    h.check("Demo ▸ Properties", ok)
    h.audit("H11 properties")
    yield from h.klik_object("Cube")
    yield 0.5
    area, _ = h.editor('PROPERTIES')
    outliner, _ = h.editor('OUTLINER')
    h.check("Properties onder de Outliner (posities na een tekenbeurt)", area is not None and outliner is not None
            and area.y < outliner.y and abs(area.x - outliner.x) < 5, (area.y, outliner.y) if area and outliner else None)
    space = area.spaces.active
    tabs = [t for t in ("render", "output", "scene", "world", "object", "modifiers", "data", "material", "physics")
            if getattr(space, f"show_properties_{t}", False)]
    h.check("Alleen de Object-tab", tabs == ["object"] and space.context == 'OBJECT', (tabs, space.context))
    window = h.venster()
    with bpy.context.temp_override(window=window, screen=window.screen, area=area):
        transform = bpy.types.OBJECT_PT_transform.poll(bpy.context)
        relaties = bpy.types.OBJECT_PT_relations.poll(bpy.context)
    h.check("Panel Transform wel, Relations niet", transform and not relaties, (transform, relaties))
    h.schermafdruk("h11_properties")
    ok = yield from h.wacht_op_stap("location")
    h.check("Kubus geselecteerd ▸ Location", ok)
    obj("Cube").location.x = 2.0
    ok = yield from h.wacht_op_stap("rotation")
    h.check("Location X = 2 (direct gezet, als intypen) ▸ Rotation", ok)
    obj("Cube").rotation_euler.z = 0.785398
    ok = yield from h.wacht_op_stap("scale")
    h.check("Rotation Z = 45 ▸ Scale", ok)
    obj("Cube").scale.z = 3.0
    ok = yield from h.wacht_op_stap("slepen")
    h.check("Scale Z = 3 ▸ Slepen", ok)
    obj("Cube").location.y += 0.8
    ok = yield from h.wacht_op_stap("eindopdracht", "h11-exacte-getallen")
    h.check("Location Y verschoven ▸ Eindopdracht", ok)
    h.check("Verse scene: kubus terug op de oorsprong", obj("Cube").location.length < 1e-4)
    obj("Cube").location = (3, 3, 1)
    obj("Sphere").location = (-3, 3, 1)
    obj("Sphere").scale = (0.5, 0.5, 0.5)
    obj("Cylinder").location = (0, -3, 1)
    obj("Cylinder").rotation_euler.x = 1.570796
    ok = yield from h.wacht_op_stap("terugblik", "h11-exacte-getallen")
    h.check("Drie objecten op exacte getallen ▸ Terugblik", ok)
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h12-ouders-en-kinderen", 15)
    h.check("H11 klaar ▸ H12", ok)


def h12():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("meerdere", "h12-ouders-en-kinderen")
    h.check("Demo ▸ Meerdere selecteren", ok)
    h.audit("H12 meerdere")
    yield from selecteer("Moon", "Planet")
    ok = yield from h.wacht_op_stap("ouder")
    h.check("Klik maan, Shift-klik planeet ▸ Ouder", ok)
    h.audit("H12 ouder")
    hoe = yield from kies_uit_menu('P', (lambda: obj("Moon").parent is not None,
                                         lambda: h.operator_in('VIEW_3D', bpy.ops.object.parent_set, type='OBJECT')), ctrl=True)
    ok = yield from h.wacht_op_stap("meedraaien")
    h.check(f"Ctrl+P, Object ({hoe}) ▸ Meedraaien", ok)
    maan_voor = obj("Moon").matrix_world.translation.copy()
    yield from h.klik_object("Planet")
    yield from h.g_typ('R', 'Z', "90")
    ok = yield from h.wacht_op_stap("boom")
    h.check("Planeet gedraaid ▸ Boom; de maan draaide mee", ok
            and (obj("Moon").matrix_world.translation - maan_voor).length > 0.5)
    yield 0.8
    h.schermafdruk("h12_boom")
    h.op("verder")
    ok = yield from h.wacht_op_stap("loskoppelen")
    h.check("Verder ▸ Loskoppelen", ok)
    yield from h.klik_object("Moon")
    hoe = yield from kies_uit_menu('P', (lambda: obj("Moon").parent is None,
                                         lambda: h.operator_in('VIEW_3D', bpy.ops.object.parent_clear, type='CLEAR')), alt=True)
    ok = yield from h.wacht_op_stap("eindopdracht", "h12-ouders-en-kinderen")
    h.check(f"Alt+P, Clear Parent ({hoe}) ▸ Eindopdracht", ok)
    keuze1 = yield from ouder("Moon", "Planet")
    keuze2 = yield from ouder("Planet", "Sun")
    h.check("Selectie voor Parent (echte klikken)", True, f"{keuze1} | {keuze2}")
    yield from h.klik_object("Sun")
    yield from h.g_typ('R', 'Z', "90")
    ok = yield from h.wacht_op_stap("terugblik", "h12-ouders-en-kinderen")
    h.check("Zonnestelsel gekoppeld en gedraaid ▸ Terugblik", ok,
            [(o.name, o.parent.name if o.parent else None) for o in h.venster().scene.objects])
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h13-groeperen", 15)
    h.check("H12 klaar ▸ H13", ok)


def h13():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("collecties", "h13-groeperen")
    h.check("Demo ▸ Collections", ok)
    h.op("verder")
    ok = yield from h.wacht_op_stap("naar-collectie")
    h.check("Verder ▸ Naar collection", ok)
    h.audit("H13 naar collection")
    yield from naar_collectie("Vormen", "Cube", "Sphere")
    ok = yield from h.wacht_op_stap("verbergen")
    h.check("Kubus en bol in collection Vormen (operator als terugval voor het M-menu) ▸ Verbergen", ok)
    yield 0.4
    h.schermafdruk("h13_outliner")
    h.klik(*h.outliner_oogje(1))
    ok = yield from h.wacht_op_stap("eindopdracht", "h13-groeperen")
    h.check("Oogje achter Vormen ▸ Fase-project", ok)
    # Sneeuwpop: drie bollen (groot, middel, klein), een neus en een hoed.
    namen = []
    for soort, schaal, z in (("UV Sphere", "1", "1"), ("UV Sphere", "0.7", "2.6"), ("UV Sphere", "0.5", "3.7"),
                             ("Cone", "0.2", "3.7"), ("Cylinder", "0.4", "4.4")):
        voor = {o.name for o in h.venster().scene.objects}
        yield from h.menu_zoek('A', soort, shift=True)
        nieuw = [o.name for o in h.venster().scene.objects if o.name not in voor]
        if not nieuw:
            continue
        namen.append(nieuw[0])
        yield from h.g_typ('S', None, schaal)
        yield from h.g_typ('G', 'Z', z)
    h.check("Vijf onderdelen toegevoegd via Shift+A", len(namen) == 5, namen)
    yield from naar_collectie("Sneeuwpop", *namen)
    ok = yield from h.wacht_op_stap("terugblik", "h13-groeperen")
    h.check("Sneeuwpop in een collection ▸ Terugblik", ok,
            [(o.name, round(o.location.z, 1)) for o in h.venster().scene.objects])
    yield 0.5
    h.schermafdruk("h13_sneeuwpop")
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 13, 15)
    h.check("H13 klaar", ok, m.modus)
    kaarten = sorted(p.name for p in (h.UITVOER / "afbeeldingen").glob("*.png"))
    h.check("Voortgangskaart H13 gemaakt", any("H13" in k for k in kaarten), kaarten)


HOOFDSTUKKEN = {"h11-exacte-getallen": h11, "h12-ouders-en-kinderen": h12, "h13-groeperen": h13}


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    begonnen = False
    for les_id, hoofdstuk in HOOFDSTUKKEN.items():
        begonnen = begonnen or m.les["id"] == les_id
        if begonnen:
            yield from hoofdstuk()


h.draai(test)
