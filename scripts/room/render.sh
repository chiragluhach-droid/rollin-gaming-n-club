#!/bin/zsh
# Makes all pictures of the 3D room again (Blender 5), about a quarter of an hour. Then npm run typecheck.  render.sh [folder for the big files]
cd "${0:A:h}"
B=/Applications/Blender.app/Contents/MacOS/Blender
OUT=${1:-${TMPDIR:-/tmp}/rollin-room}; mkdir -p $OUT
q() { "$B" -b --factory-startup -P room.py -- "$@" 2>&1 | grep -E "Error|line [0-9]+, in" }
for m in games club; do q spin $m -34 34 35 1200 64 "$OUT"; done
python3 finish.py spin "$OUT"
for m in show games club; do uv run -q --no-project --with opencv-python-headless --with numpy python sway.py "$OUT" ../../public/room $m & done; wait
echo ALL DONE
