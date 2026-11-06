# SPDX-License-Identifier: GPL-3.0-or-later
"""App-template Axionomy Comic Con: dunne schil die het pakket comiccon/ laadt (zoals D-03)."""

import sys
from pathlib import Path

# .../app_template_scripts/startup/bl_app_templates_system/AxionomyComicCon/__init__.py → pakketmap
_PAKKETMAP = Path(__file__).resolve().parents[4]

if str(_PAKKETMAP) not in sys.path:
    sys.path.insert(0, str(_PAKKETMAP))

import comiccon  # noqa: E402


def register():
    comiccon.register()


def unregister():
    comiccon.unregister()
