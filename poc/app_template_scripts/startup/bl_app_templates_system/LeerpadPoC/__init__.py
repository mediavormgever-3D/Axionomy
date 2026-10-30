# SPDX-License-Identifier: GPL-3.0-or-later
"""App-template LeerpadPoC: dunne schil die het PoC-pakket uit poc/ laadt (D-03, D-25)."""

import sys
from pathlib import Path

# .../poc/app_template_scripts/startup/bl_app_templates_system/LeerpadPoC/__init__.py → .../poc
_POC_MAP = Path(__file__).resolve().parents[4]

if str(_POC_MAP) not in sys.path:
    sys.path.insert(0, str(_POC_MAP))

import poc_leerpad  # noqa: E402


def register():
    poc_leerpad.register()


def unregister():
    poc_leerpad.unregister()
