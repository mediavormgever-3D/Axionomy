# SPDX-License-Identifier: GPL-3.0-or-later
"""De kern: de bezoeker, de scènes, de begeleiding (tik), de interface en het renderen.

Verloop voor één bezoeker:
1. Start (of Volgende bezoeker): een lege wereld en het venster "Hoe heet je?".
2. Scène 1 wordt gebouwd met de naam. De andere pas als de bezoeker erheen gaat.
3. Elke scène heeft een paar stappen. De tik kijkt 5× per seconde of de stap gedaan is.
4. Render maakt een plaatje (en bij een animatie ook een filmpje) in Afbeeldingen\\Axionomy\\Comic Con.
"""

import time

import bpy
from bpy.app.handlers import persistent

from . import coach, instellingen, interface, naam as naammod, render, sneltoetsen, ui
from .scenes import desintegreren, groeien, opblazen, slopen, vuur
from .stappen import Voortgang

SCENES = (opblazen, slopen, desintegreren, groeien, vuur)
TIK = 0.2
GOED_DUUR = 1.4
LOBBY = "Comic Con"


class Toestand:
    def __init__(self):
        self.naam = ""
        self.actief = None          # index in SCENES, of None (lobby)
        self.voortgang = {}         # scene-id → Voortgang
        self.melding = ""           # korte melding bovenaan de kaart (bijv. tijdens renderen)
        self.gestart = False

    def scene_def(self):
        return SCENES[self.actief] if self.actief is not None else None

    def v(self):
        d = self.scene_def()
        return self.voortgang.get(d.ID) if d else None


T = Toestand()


def venster():
    wm = bpy.context.window_manager
    for w in wm.windows:
        if not w.screen.is_temporary:
            return w
    return None


def scene_van(scene_def):
    for sc in bpy.data.scenes:
        if sc.get("cc_id") == scene_def.ID:
            return sc
    return None


def gemarkeerd(context):
    """Welke velden en knoppen nu oplichten (de huidige stap)."""
    d, v = T.scene_def(), T.v()
    if d is None or v is None or context.scene.get("cc_id") != d.ID:
        return set()
    if v.stap >= len(d.STAPPEN) or time.monotonic() < v.goed_tot:
        return set()
    return d.STAPPEN[v.stap].markeer


# --- verloop -------------------------------------------------------------------------------

def lobby():
    """De lege wereld waarin de bezoeker zijn naam typt."""
    sc = bpy.data.scenes.get(LOBBY)
    if sc is None:
        sc = bpy.data.scenes[0]
        sc.name = LOBBY
    for obj in list(sc.objects):
        bpy.data.objects.remove(obj)
    if sc.world is None:
        sc.world = bpy.data.worlds.new(LOBBY)
    from .scenes import basis
    basis.wereldkleur(sc, (0.02, 0.015, 0.05), 1.0)
    sc.render.engine = 'BLENDER_EEVEE'
    return sc


def start_bezoeker(naam):
    naam = naammod.schoon(naam)
    if not naam:
        return False
    T.naam = naam
    T.voortgang = {}
    ga_naar(0)
    return True


def ga_naar(index):
    """Naar scène `index`; bouwt hem als hij er nog niet is."""
    if not T.naam or render.bezig():
        return
    w = venster()
    d = SCENES[index]
    sc = scene_van(d)
    if sc is None:
        T.melding = "Even bouwen…"
        coach.ververs()
        sc = d.bouw(T.naam)
        T.melding = ""
    if bpy.context.screen and bpy.context.screen.is_animation_playing:
        with bpy.context.temp_override(window=w):
            bpy.ops.screen.animation_cancel(restore_frame=False)
    T.actief = index
    if d.ID not in T.voortgang:
        T.voortgang[d.ID] = Voortgang(d)
        T.voortgang[d.ID].nieuwe_stap(sc)
    if w is not None:
        w.scene = sc
        sc.frame_current = sc.frame_start
        interface.richt_in(w, d, sc)
        stap = huidige_stap()
        if stap and stap.tab:
            interface.zet_tab(w, stap.tab)
    coach.ververs()


def huidige_stap():
    d, v = T.scene_def(), T.v()
    if d is None or v is None or v.stap >= len(d.STAPPEN):
        return None
    return d.STAPPEN[v.stap]


def volgende_stap(handmatig=False):
    d, v = T.scene_def(), T.v()
    if d is None or v is None or v.stap >= len(d.STAPPEN):
        return
    sc = scene_van(d)
    v.stap += 1
    v.goed_tot = 0.0 if handmatig else time.monotonic() + GOED_DUUR
    v.nieuwe_stap(sc)
    stap = huidige_stap()
    w = venster()
    if stap and stap.tab and w is not None:
        interface.zet_tab(w, stap.tab)
    coach.ververs()
    ui.ververs()


def volgende_bezoeker():
    """Alles weg: de scènes, hun objecten en materialen. Daarna weer de lobby en het naamvenster."""
    if render.bezig():
        return
    w = venster()
    if bpy.context.screen and bpy.context.screen.is_animation_playing:
        with bpy.context.temp_override(window=w):
            bpy.ops.screen.animation_cancel(restore_frame=False)
    sc = lobby()
    if w is not None:
        w.scene = sc
    for oud in [s for s in bpy.data.scenes if s.get("cc_id")]:
        bpy.data.scenes.remove(oud, do_unlink=True)
    for col in list(bpy.data.collections):   # bijv. RigidBodyWorld en de blokken van Slopen; de lobby heeft er geen
        bpy.data.collections.remove(col)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    T.naam, T.actief, T.voortgang, T.melding = "", None, {}, ""
    if w is not None:
        interface.richt_in(w, None, sc)
    coach.ververs()
    ui.ververs()
    vraag_naam()


def vraag_naam():
    def open_venster():
        w = venster()
        if w is None or T.naam:
            return None
        area = interface.viewport_area(w)
        with bpy.context.temp_override(window=w, screen=w.screen, area=area):
            bpy.ops.comiccon.naam('INVOKE_DEFAULT')
        return None
    bpy.app.timers.register(open_venster, first_interval=0.3)


# --- de tik --------------------------------------------------------------------------------

def tik():
    d, v = T.scene_def(), T.v()
    if d is not None and v is not None and v.stap < len(d.STAPPEN):
        sc = scene_van(d)
        if sc is not None and time.monotonic() >= v.goed_tot:
            v._scene = sc
            try:
                klaar = d.STAPPEN[v.stap].klaar(v)
            except Exception:  # een controle mag de tik nooit stoppen
                import traceback
                traceback.print_exc()
                klaar = False
            if klaar:
                volgende_stap()
    render.tik()
    coach.tik()


def _tik():
    try:
        tik()
    except Exception:
        import traceback
        traceback.print_exc()
    return TIK


@persistent
def _frame_veranderd(scene, _depsgraph=None):
    v = T.v()
    if v is not None and scene.get("cc_id") == T.scene_def().ID and not render.bezig():
        v.frames_gezien.add(scene.frame_current)


def _start():
    w = venster()
    if w is None:
        return 0.1
    interface.zet_voorkeuren()
    interface.filter_panels()
    sneltoetsen.pas_toe()
    sc = lobby()
    w.scene = sc
    interface.richt_in(w, None, sc)
    T.gestart = True
    if instellingen.VOLLEDIG_SCHERM:
        with bpy.context.temp_override(window=w):
            try:
                bpy.ops.wm.window_fullscreen_toggle()
            except RuntimeError:
                pass
    vraag_naam()
    return None


def register():
    if not bpy.app.background:
        interface.zet_voorkeuren()  # nu al: Blender kijkt pas daarna of hij het splash-scherm toont
    for d in SCENES:
        for _, klasse in d.PROPS:
            bpy.utils.register_class(klasse)
        for attr, klasse in d.PROPS:
            setattr(bpy.types.Scene, attr, bpy.props.PointerProperty(type=klasse))
    ui.register()
    for d in SCENES:
        for klasse in d.PANELS:
            bpy.utils.register_class(klasse)
    coach.register()
    render.register()
    bpy.app.handlers.frame_change_post.append(_frame_veranderd)
    if not bpy.app.background:
        bpy.app.timers.register(_tik, first_interval=TIK, persistent=True)
        bpy.app.timers.register(_start, first_interval=0.0)


def unregister():
    for f in (_tik, _start):
        if bpy.app.timers.is_registered(f):
            bpy.app.timers.unregister(f)
    if _frame_veranderd in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.remove(_frame_veranderd)
    render.unregister()
    coach.unregister()
    sneltoetsen.herstel()
    interface.herstel_panels()
    for d in reversed(SCENES):
        for klasse in reversed(d.PANELS):
            if klasse.is_registered:
                bpy.utils.unregister_class(klasse)
    ui.unregister()
    for d in reversed(SCENES):
        for attr, klasse in d.PROPS:
            if hasattr(bpy.types.Scene, attr):
                delattr(bpy.types.Scene, attr)
            bpy.utils.unregister_class(klasse)
