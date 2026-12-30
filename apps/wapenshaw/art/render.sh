#!/bin/sh
# Rebuilds the site's pictures from the 3D scene. See ../README.md.
#   sh art/render.sh                 everything
#   sh art/render.sh setup           Blender's Python package and the textures
#   sh art/render.sh hall            the hall, and each weapon lit up
#   sh art/render.sh turn nuprint    one weapon's 72 views
#   sh art/render.sh pictures        the renders in art/renders/ into src/assets/
set -e
cd "$(dirname "$0")/.."
R=art/renders
PY=.venv/Scripts/python.exe; [ -d .venv/bin ] && PY=.venv/bin/python
setup() {
  [ -d .venv ] || uv venv -q -p 3.13 .venv
  uv pip install -q -p .venv bpy==5.3.1 numpy==2.6.0
  PY=.venv/Scripts/python.exe; [ -d .venv/bin ] && PY=.venv/bin/python
  $PY art/textures.py
}
hover() { $PY art/scene.py plate "$R/hover-$1.png" 3200 48 "hover=$1" "crop=$2"; }
hall() {
  mkdir -p $R
  $PY art/scene.py plate $R/hall.png 3200 72 pos
  hover farpane .2931,.4531,.17,.72
  hover nuprint .42,.58,.17,.72
  hover ocb .5469,.7069,.17,.72
}
turn() { mkdir -p $R/spin; $PY art/scene.py turn "$1" $R/spin 900 32 0 72 72; }
pictures() { sh art/pictures.sh $R; }
case "${1:-all}" in
  setup|hall|pictures) "$1" ;;
  turn) turn "${2:?which weapon?}" ;;
  all) setup; hall; for k in farpane nuprint ocb; do turn $k; done; pictures ;;
  *) echo "unknown step: $1" >&2; exit 1 ;;
esac
