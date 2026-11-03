# SPDX-License-Identifier: GPL-3.0-or-later
"""Scenariotest H53–H56: rigid body, cloth, particles, rook en vloeistof.

Begint met de voortgang na H52. De simulaties lopen echt: spatie, wachten op de frames, stoppen en
terug met Shift+pijl links, en de uitkomst gemeten aan wat Blender tekent. Klikken op objecten en in
de Outliner zijn echt. Direct gezet (en zo genoemd): tabs en knoppen in de Properties-editor (Rigid
Body, Cloth, Collision, het plusje), velden daarin, en Quick Smoke en Quick Liquid.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

import gui_hulp as h  # noqa: E402

obj = h.object_


def kies(naam):
    yield from h.outliner_klik(naam)


def knop(operator, **kwargs):
    h.operator_in('PROPERTIES', operator, **kwargs)
    yield 0.5


def h53():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("tab", "h53-rigid-body")
    h.check("Demo ▸ Tab", ok)
    yield 1.5
    soorten = {a.ui_type for a in h.venster().screen.areas}
    h.check("Timeline terug, node-editors weg", "TIMELINE" in soorten and not soorten & {"ShaderNodeTree", "GeometryNodeTree"}, soorten)
    yield from h.klik_object("Cube")
    yield from h.tab('PHYSICS')
    ok = yield from h.wacht_op_stap("actief")
    h.check("Kubus en tab Physics (tab direct) ▸ Actief", ok)
    h.schermafdruk("h53_physics")
    h.audit("H53 actief")
    yield from knop(bpy.ops.rigidbody.object_add, type='ACTIVE')
    ok = yield from h.wacht_op_stap("vallen")
    h.check("Rigid Body (knop direct) ▸ Vallen", ok)
    h.muis(*h.midden())
    h.toets('SPACE')
    ok = yield from h.wacht_op_stap("terug", max_s=40)
    h.check("Spatie: de kubus valt door de vloer ▸ Terug", ok, bpy.context.scene.frame_current)
    h.audit("H53 terug")
    h.toets('SPACE')
    yield 0.4
    h.toets('LEFT_ARROW', shift=True)
    ok = yield from h.wacht_op_stap("vloer")
    h.check("Spatie en Shift+pijl links ▸ Vloer", ok, bpy.context.scene.frame_current)
    yield from kies("Floor")
    yield from knop(bpy.ops.rigidbody.object_add, type='PASSIVE')
    ok = yield from h.wacht_op_stap("botsen")
    h.check("Vloer: Rigid Body, Passive (direct) ▸ Botsen", ok)
    h.toets('SPACE')
    ok = yield from h.wacht_op_stap("eindopdracht", "h53-rigid-body", 40)
    h.check("Spatie: de kubus landt op de vloer ▸ Eindopdracht", ok, (bpy.context.scene.frame_current, obj("Cube").matrix_world.translation.z if obj("Cube") else None))
    yield 1.0
    h.check("Eindopdracht: de bal hangt boven de toren", obj("Ball") is not None and obj("Ball").location.z > 6)
    h.check("Eindopdracht: geen oude simulatie meer", obj("Cube").rigid_body is None and bpy.context.scene.frame_current == 1,
            (bpy.context.scene.frame_current,))
    for naam, soort in (("Floor", 'PASSIVE'), ("Cube", 'ACTIVE'), ("Block", 'ACTIVE'), ("Block.001", 'ACTIVE'), ("Ball", 'ACTIVE')):
        yield from kies(naam)
        yield from knop(bpy.ops.rigidbody.object_add, type=soort)
    h.check("Alles nog op frame 1", bpy.context.scene.frame_current == 1, bpy.context.scene.frame_current)
    h.schermafdruk("h53_toren")
    yield from h.afspelen(70, max_s=60)
    ok = yield from h.wacht_op_stap("terugblik", "h53-rigid-body", 20)
    h.check("Vijf objecten, afspelen tot frame 60 ▸ Terugblik", ok, bpy.context.scene.frame_current)
    h.schermafdruk("h53_ingestort")
    dg = bpy.context.evaluated_depsgraph_get()
    h.check("De bal is echt gevallen", obj("Ball").evaluated_get(dg).matrix_world.translation.z < 5.5, obj("Ball").evaluated_get(dg).matrix_world.translation.z)
    h.toets('SPACE') if bpy.context.screen.is_animation_playing else None
    yield 0.4
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h54-cloth", 15)
    h.check("H53 klaar ▸ H54", ok)


def h54():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("cloth", "h54-cloth")
    h.check("Demo ▸ Cloth", ok)
    yield 1.5
    h.check("Geen rigid-body-wereld meer over", bpy.context.scene.rigidbody_world is None)
    yield from h.outliner_klik("Doek")
    yield from h.tab('PHYSICS')
    yield from knop(bpy.ops.object.modifier_add, type='CLOTH')
    ok = yield from h.wacht_op_stap("vallen")
    h.check("Doek, Cloth (knop direct) ▸ Vallen", ok)
    h.muis(*h.midden())
    h.toets('SPACE')
    ok = yield from h.wacht_op_stap("terug", max_s=60)
    h.check("Spatie: het doek valt ▸ Terug", ok, bpy.context.scene.frame_current)
    yield 0.2
    h.schermafdruk("h54_erdoorheen")
    yield from h.stop_en_terug()
    ok = yield from h.wacht_op_stap("collision")
    h.check("Stop en terug ▸ Collision", ok)
    yield from h.outliner_klik("Ball")
    yield from knop(bpy.ops.object.modifier_add, type='COLLISION')
    ok = yield from h.wacht_op_stap("plooien")
    h.check("Bol, Collision (knop direct) ▸ Plooien", ok)
    h.toets('SPACE')
    ok = yield from h.wacht_op_stap("eindopdracht", "h54-cloth", 90)
    h.check("Spatie: het doek blijft op de bol hangen ▸ Eindopdracht", ok, bpy.context.scene.frame_current)
    yield 1.5
    h.check("Eindopdracht: er is een kist, en het afspelen is gestopt", obj("Kist") is not None and not bpy.context.screen.is_animation_playing)
    yield from h.outliner_klik("Doek")
    yield from knop(bpy.ops.object.modifier_add, type='CLOTH')
    yield from h.outliner_klik("Ball")
    yield from knop(bpy.ops.object.modifier_add, type='COLLISION')
    yield from h.outliner_klik("Kist")
    yield from knop(bpy.ops.object.modifier_add, type='COLLISION')
    yield from h.afspelen(45, max_s=90)
    ok = yield from h.wacht_op_stap("terugblik", "h54-cloth", 20)
    h.check("Doek over bol en kist ▸ Terugblik", ok, bpy.context.scene.frame_current)
    h.schermafdruk("h54_kleed")
    h.toets('SPACE') if bpy.context.screen.is_animation_playing else None
    yield 0.4
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h55-particles", 15)
    h.check("H54 klaar ▸ H55", ok)


def h55():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("tab", "h55-particles")
    h.check("Demo ▸ Tab", ok)
    yield 1.5
    yield from h.outliner_klik("Emitter")
    yield from h.tab('PARTICLES')
    ok = yield from h.wacht_op_stap("toevoegen")
    h.check("Emitter en tab Particles (tab direct) ▸ Toevoegen", ok)
    h.schermafdruk("h55_tab")
    yield from knop(bpy.ops.object.particle_system_add)
    ok = yield from h.wacht_op_stap("afspelen")
    h.check("Plusje (direct) ▸ Afspelen", ok)
    h.muis(*h.midden())
    h.toets('SPACE')
    ok = yield from h.wacht_op_stap("terug", max_s=30)
    h.check("Spatie, de deeltjes vliegen echt weg ▸ Terug", ok)
    h.schermafdruk("h55_deeltjes")
    yield from h.stop_en_terug()
    ok = yield from h.wacht_op_stap("aantal")
    h.check("Stop en terug ▸ Aantal", ok)
    instelling = obj("Emitter").particle_systems[0].settings
    instelling.count = 200
    ok = yield from h.wacht_op_stap("snelheid")
    h.check("Number 200 (direct) ▸ Snelheid", ok)
    instelling.normal_factor = 5.0
    ok = yield from h.wacht_op_stap("vorm")
    h.check("Normal 5 (direct) ▸ Vorm", ok)
    instelling.render_type = 'OBJECT'
    instelling.instance_object = obj("Druppel")
    instelling.particle_size = 1.0
    ok = yield from h.wacht_op_stap("eindopdracht", "h55-particles")
    h.check("Render As Object, Druppel (direct) ▸ Eindopdracht", ok)
    yield 1.0
    h.check("Eindopdracht: nog geen particle system", len(obj("Emitter").particle_systems) == 0)
    yield from h.outliner_klik("Emitter")
    yield from h.tab('PARTICLES')  # zonder gekozen object valt de tab terug; de student klikt hem ook weer aan
    yield from knop(bpy.ops.object.particle_system_add)
    instelling = obj("Emitter").particle_systems[0].settings
    instelling.count, instelling.normal_factor, instelling.lifetime = 300, 5.0, 30
    instelling.render_type = 'OBJECT'
    instelling.instance_object = obj("Druppel")
    instelling.particle_size = 1.0
    yield from h.afspelen(35, max_s=30)
    ok = yield from h.wacht_op_stap("terugblik", "h55-particles", 20)
    h.check("Fontein met druppels ▸ Terugblik", ok, bpy.context.scene.frame_current)
    h.schermafdruk("h55_fontein")
    h.toets('SPACE') if bpy.context.screen.is_animation_playing else None
    yield 0.4
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.les["id"] == "h56-vloeistof-en-rook", 15)
    h.check("H55 klaar ▸ H56", ok)


def h56():
    m = h.motor()
    h.toets('ESC')
    ok = yield from h.wacht_op_stap("rook", "h56-vloeistof-en-rook")
    h.check("Demo ▸ Rook", ok)
    yield 1.5
    yield from h.klik_object("Cube")
    h.audit("H56 rook")
    # De menu-items zelf: rechtsklik opent Blenders contextmenu, dat staat gefilterd op deze items.
    h.operator_in('VIEW_3D', bpy.ops.object.quick_smoke)
    ok = yield from h.wacht_op_stap("afspelen", max_s=15)
    h.check("Quick Smoke (direct) ▸ Afspelen", ok, [o.name for o in bpy.data.objects])
    h.check("De weergave blijft Solid", h.viewport()[2].shading.type == 'SOLID', h.viewport()[2].shading.type)
    h.muis(*h.midden())
    h.toets('SPACE')
    ok = yield from h.wacht_op_stap("terug", max_s=120)
    h.check("Spatie, rook rekent tot frame 20 ▸ Terug", ok, bpy.context.scene.frame_current)
    yield 0.3
    h.schermafdruk("h56_rook")
    geevalueerd = obj("Smoke Domain").evaluated_get(bpy.context.evaluated_depsgraph_get())
    dichtheid = next(md for md in geevalueerd.modifiers if md.type == 'FLUID').domain_settings.density_grid
    h.check("Er is echt rook berekend", len(dichtheid) > 0 and max(dichtheid[:]) > 0.01, len(dichtheid))
    yield from h.stop_en_terug()
    ok = yield from h.wacht_op_stap("resolutie")
    h.check("Stop en terug ▸ Resolutie", ok)
    next(md for md in obj("Smoke Domain").modifiers if md.type == 'FLUID').domain_settings.resolution_max = 48
    ok = yield from h.wacht_op_stap("vloeistof", max_s=15)
    h.check("Resolution Divisions 48 (direct) ▸ Vloeistof", ok)
    yield 1.5
    h.check("Vloeistof: de rook is weg", obj("Smoke Domain") is None, [o.name for o in bpy.data.objects])
    yield from h.klik_object("Cube")
    h.operator_in('VIEW_3D', bpy.ops.object.quick_liquid)
    ok = yield from h.wacht_op_stap("water", max_s=15)
    h.check("Quick Liquid (direct) ▸ Water", ok, [o.name for o in bpy.data.objects])
    yield 0.5
    h.check("Quick Liquid zet de weergave op Wireframe", h.viewport()[2].shading.type == 'WIREFRAME', h.viewport()[2].shading.type)
    h.muis(*h.midden())
    h.toets('SPACE')
    yield from h.wacht_tot(lambda: bpy.context.scene.frame_current >= 12, 120)
    h.schermafdruk("h56_water")
    ok = yield from h.wacht_op_stap("eindopdracht", "h56-vloeistof-en-rook", 120)
    h.check("Spatie, water rekent tot frame 15 ▸ Eindopdracht", ok, bpy.context.scene.frame_current)
    yield 1.5
    yield from h.outliner_klik("Ball")
    h.operator_in('VIEW_3D', bpy.ops.object.quick_smoke)
    yield 0.6
    yield from h.afspelen(18, max_s=120)
    ok = yield from h.wacht_op_stap("terugblik", "h56-vloeistof-en-rook", 20)
    h.check("Bol met Quick Smoke, afspelen ▸ Terugblik", ok, bpy.context.scene.frame_current)
    h.schermafdruk("h56_eind")
    h.toets('SPACE') if bpy.context.screen.is_animation_playing else None
    yield 0.4
    h.op("verder")
    ok = yield from h.wacht_tot(lambda: m.modus == "einde" or m.les["nummer"] > 56, 20)
    h.check("H56 klaar", ok, m.modus)


HOOFDSTUKKEN = {"h53-rigid-body": h53, "h54-cloth": h54, "h55-particles": h55, "h56-vloeistof-en-rook": h56}


def test():
    m = h.motor()
    ok = yield from h.wacht_tot(lambda: m.modus != "laden", 15)
    h.check("Motor gestart", ok and not m.fouten, m.fouten[:3])
    h.check("Venster zichtbaar", h.venster_zichtbaar())
    begonnen = False
    for les_id, hoofdstuk in HOOFDSTUKKEN.items():
        begonnen = begonnen or m.les["id"] == les_id
        if begonnen:
            yield from hoofdstuk()


h.draai(test)
