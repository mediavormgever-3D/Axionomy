# SPDX-License-Identifier: GPL-3.0-or-later
"""Hulp bij het schrijven van het UI-register: toon de keymap-items uit Blenders eigen definitie.

    app/blender/blender.exe -b --factory-startup --python tools/keymap_dump.py -- "UV Editor" Image [--zoek uv.]
"""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(bpy.utils.resource_path('LOCAL')) / "scripts" / "presets" / "keyconfig" / "keymap_data"))
import blender_default  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
zoek = args[args.index("--zoek") + 1] if "--zoek" in args else ""
if "--zoek" in args:
    args = args[:args.index("--zoek")]
keymaps = {naam: data["items"] for naam, _, data in blender_default.generate_keymaps(blender_default.Params(select_mouse='LEFTMOUSE'))}
if not args:
    print("KEYMAPS", sorted(keymaps))
for naam in args:
    print(f"== {naam}")
    for idname, toets, props in keymaps[naam]:
        if zoek in idname:
            mod = "".join(m for m, a in (("S", "shift"), ("C", "ctrl"), ("A", "alt")) if toets.get(a)) + ("*" if toets.get("any") else "")
            eigen = dict(props["properties"]) if props and props.get("properties") else {}
            print(f"  {idname:32} {toets['type']:18} {toets['value']:11} {mod:4} {eigen.get('name', '') or ''}")
