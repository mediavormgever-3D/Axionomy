#!/usr/bin/env bash
# Scenariotest in een echt Blender-venster op Linux (Xvfb). Gebruik: draai_gui.sh <script.py> [blender]
# Echte muis en toetsenbord worden genegeerd (--enable-event-simulate); de test typt zelf.
set -e
HIER="$(cd "$(dirname "$0")" && pwd)"
PAKKET="$(cd "$HIER/../.." && pwd)"
BLENDER="${2:-$PAKKET/app/blender/blender}"
TMP="${COMICCON_TEST_TMP:-/tmp/comiccon-test}"
rm -rf "$TMP"; mkdir -p "$TMP/blender" "$TMP/uit"
export BLENDER_USER_RESOURCES="$TMP/blender" BLENDER_SYSTEM_SCRIPTS="$PAKKET/app_template_scripts"
export COMICCON_UITVOER="$TMP/uit" COMICCON_GEEN_VERKENNER=1 COMICCON_GEEN_VOLLEDIG_SCHERM=1
export COMICCON_RENDER_PROCENT="${COMICCON_RENDER_PROCENT:-25}" COMICCON_SAMPLES="${COMICCON_SAMPLES:-4}"
export COMICCON_TEST_UIT="${COMICCON_TEST_UIT:-$PAKKET/testresultaten/comiccon}"
export WAYLAND_DISPLAY= PYTHONPATH="$PAKKET"
xvfb-run -a -s "-screen 0 1600x900x24" "$BLENDER" --app-template AxionomyComicCon --enable-event-simulate --python "$HIER/$1"
