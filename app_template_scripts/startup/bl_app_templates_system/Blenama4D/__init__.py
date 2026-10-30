# SPDX-License-Identifier: GPL-3.0-or-later
"""App-template Blenama4D: dunne schil die de lesmotor uit leerpad/ laadt (D-03)."""

import sys
from pathlib import Path

# .../app_template_scripts/startup/bl_app_templates_system/Blenama4D/__init__.py → pakketmap
_PAKKETMAP = Path(__file__).resolve().parents[4]

if str(_PAKKETMAP) not in sys.path:
    sys.path.insert(0, str(_PAKKETMAP))

import leerpad  # noqa: E402


def register():
    leerpad.register()


def unregister():
    leerpad.unregister()
