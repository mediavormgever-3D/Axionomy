# SPDX-License-Identifier: GPL-3.0-or-later
"""Renderen in stappen: physics vastleggen (bake), plaatje van het hoogtepunt, filmpje, afspelen.

Elke stap is een gewone Blender-render (F12-venster). De volgende stap start pas als Blender meldt
dat de vorige klaar is (render_complete). Physics bakken eerst, zodat het filmpje precies laat zien
wat de bezoeker in de viewport zag, ook als de tijdlijn nooit helemaal was afgespeeld.

Uitvoer: Afbeeldingen\\Axionomy\\Comic Con (paden.uitvoermap).
"""

import time

import bpy
from bpy.app.handlers import persistent

from . import paden

_fase = None          # None, "bak", "plaatje", "film"
_info = {}
_klaar_tot = 0.0
_klaar_tekst = ""


def bezig():
    return _fase is not None


def status():
    if _fase == "bak":
        return "Blender rekent de physics uit… even geduld."
    if _fase == "plaatje":
        return "Renderen: het plaatje van het hoogtepunt…"
    if _fase == "film":
        return f"Renderen: frame {_info.get('frames', 0)} van {_info.get('eind', 0)}. Kijk in het render-venster!"
    if _klaar_tekst and time.monotonic() < _klaar_tot:
        return _klaar_tekst
    return ""


def _venster():
    from .kern import venster
    return venster()


def _override(w):
    from .interface import viewport_area
    area = viewport_area(w)
    region = next((r for r in area.regions if r.type == 'WINDOW'), None) if area else None
    return dict(window=w, screen=w.screen, area=area, region=region)


def _heeft_fluid(sc):
    return any(m.type == 'FLUID' and m.fluid_type == 'DOMAIN' for obj in sc.objects for m in obj.modifiers)


def _heeft_physics(sc):
    if sc.rigidbody_world is not None:
        return True
    for obj in sc.objects:
        if obj.particle_systems or any(m.type in {'CLOTH', 'SOFT_BODY'} for m in obj.modifiers):
            return True
    return False


def start(scene_def, sc):
    global _fase, _info
    if bezig() or sc is None:
        return
    from .kern import T
    w = _venster()
    if w is not None and w.screen.is_animation_playing:
        with bpy.context.temp_override(window=w):
            bpy.ops.screen.animation_cancel(restore_frame=False)
    _info = {"def": scene_def, "scene": sc.name, "naam": T.naam, "frames": 0, "eind": sc.frame_end,
             "gebakken": False, "map": paden.uitvoermap(), "begin": time.monotonic()}
    _fase = "bak"
    _viewport_solid(True)
    from . import coach, ui
    coach.ververs()
    ui.ververs()
    bpy.app.timers.register(_bak, first_interval=0.15)  # eerst de melding tekenen, dan pas het (blokkerende) bakken


def _scene():
    return bpy.data.scenes.get(_info.get("scene", ""))


def _bak():
    sc = _scene()
    if sc is None:
        return _stop()
    if _heeft_fluid(sc):
        # Mantaflow (Replay-cache) doet niet mee met ptcache.bake_all: alle frames één keer
        # doorrekenen; de cache op schijf gebruikt de render daarna.
        for frame in range(sc.frame_start, sc.frame_end + 1):
            sc.frame_set(frame)
    elif _heeft_physics(sc):
        with bpy.context.temp_override(window=_venster(), scene=sc):
            bpy.ops.ptcache.free_bake_all()
            bpy.ops.ptcache.bake_all(bake=True)
        _info["gebakken"] = True
    _tijd("physics bakken")
    _plaatje()
    return None


def _plaatje():
    global _fase
    sc, d = _scene(), _info["def"]
    r = sc.render
    r.image_settings.media_type = 'IMAGE'
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    pad = _info["map"] / paden.bestandsnaam(_info["naam"], d.TITEL, "png")
    _info["plaatje"] = pad
    r.filepath = str(pad)
    r.use_file_extension = False
    sc.frame_set(d.PIEK)
    _fase = "plaatje"
    with bpy.context.temp_override(**_override(_venster()), scene=sc):
        bpy.ops.render.render('INVOKE_DEFAULT', write_still=True, scene=sc.name)


def _tijd(wat):
    """Hoe lang elke stap duurt, in de console: zo meet je de laptop van de stand (docs/11-comic-con.md)."""
    nu = time.monotonic()
    print(f"TIJD {_info['def'].TITEL}: {wat} {nu - _info.get('vorige', _info['begin']):.1f} s", flush=True)
    _info["vorige"] = nu


def _film():
    global _fase
    _tijd("plaatje")
    sc, d = _scene(), _info["def"]
    r = sc.render
    r.image_settings.media_type = 'VIDEO'
    r.image_settings.file_format = 'FFMPEG'
    r.ffmpeg.format = 'MPEG4'
    r.ffmpeg.codec = 'H264'
    r.ffmpeg.constant_rate_factor = 'HIGH'
    r.ffmpeg.ffmpeg_preset = 'GOOD'
    r.ffmpeg.audio_codec = 'NONE'
    naam = paden.bestandsnaam(_info["naam"], d.TITEL, "mp4")
    r.filepath = str(_info["map"] / naam[:-4]) + "-"   # Blender plakt er de frames en .mp4 achter
    r.use_file_extension = True
    from . import instellingen
    if instellingen.FILM_FRAMES:
        _info["eind_echt"] = sc.frame_end
        sc.frame_end = sc.frame_start + instellingen.FILM_FRAMES - 1
    sc.frame_set(sc.frame_start)
    _info["frames"] = 0
    _fase = "film"
    with bpy.context.temp_override(**_override(_venster()), scene=sc):
        bpy.ops.render.render('INVOKE_DEFAULT', animation=True, scene=sc.name)


def _klaar():
    global _fase, _klaar_tot, _klaar_tekst
    sc, d = _scene(), _info["def"]
    film = _fase == "film"
    _tijd("filmpje" if film else "plaatje")
    print(f"TIJD {d.TITEL}: totaal {time.monotonic() - _info['begin']:.1f} s", flush=True)
    _fase = None
    _viewport_solid(False)
    if sc is not None and _info.get("gebakken"):
        with bpy.context.temp_override(window=_venster(), scene=sc):
            bpy.ops.ptcache.free_bake_all()
    if film and sc is not None:
        # Afspelen vóór het terugzetten van het eindframe: de speler zoekt het bestand op de frames.
        try:
            with bpy.context.temp_override(**_override(_venster()), scene=sc):
                bpy.ops.render.play_rendered_anim()
        except RuntimeError as fout:
            print("Afspelen lukte niet:", fout)
    if sc is not None and "eind_echt" in _info:
        sc.frame_end = _info.pop("eind_echt")
    if sc is not None:
        sc.frame_set(d.PIEK)
    from .kern import T
    v = T.voortgang.get(d.ID)
    if v is not None:
        v.gerenderd = True
    _klaar_tekst = "Klaar! Je render staat in Afbeeldingen ▸ Axionomy ▸ Comic Con."
    _klaar_tot = time.monotonic() + 6.0
    _ververs()


def _viewport_solid(aan):
    """Tijdens het renderen rekent de viewport niet mee (Solid): de render gaat sneller, zeker op een laptop."""
    w = _venster()
    if w is None:
        return
    from .interface import viewport_area
    area = viewport_area(w)
    if area is None:
        return
    sh = area.spaces.active.shading
    if aan:
        _info["shading"] = sh.type
        sh.type = 'SOLID'
    elif "shading" in _info:
        sh.type = _info.pop("shading")


def _stop():
    global _fase
    sc = _scene()
    _fase = None
    _viewport_solid(False)
    if sc is not None and _info.get("gebakken"):
        with bpy.context.temp_override(window=_venster(), scene=sc):
            bpy.ops.ptcache.free_bake_all()
    _ververs()
    return None


def _ververs():
    from . import coach, ui
    coach.ververs()
    ui.ververs()


def _volgende():
    if _fase == "plaatje":
        if _info["def"].VIDEO:
            _film()
        else:
            _klaar()
    elif _fase == "film":
        _klaar()
    return None


def tik():
    pass


@persistent
def _render_klaar(_scene_, _dg=None):
    if _fase in ("plaatje", "film"):
        bpy.app.timers.register(_volgende, first_interval=0.2)


@persistent
def _render_frame(_scene_, _dg=None):
    if _fase == "film":
        _info["frames"] = _info.get("frames", 0) + 1


@persistent
def _render_gestopt(_scene_, _dg=None):
    if _fase in ("plaatje", "film"):
        bpy.app.timers.register(_stop, first_interval=0.1)


def register():
    bpy.app.handlers.render_complete.append(_render_klaar)
    bpy.app.handlers.render_post.append(_render_frame)
    bpy.app.handlers.render_cancel.append(_render_gestopt)


def unregister():
    for lijst, f in ((bpy.app.handlers.render_complete, _render_klaar), (bpy.app.handlers.render_post, _render_frame),
                     (bpy.app.handlers.render_cancel, _render_gestopt)):
        if f in lijst:
            lijst.remove(f)
