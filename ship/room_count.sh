#!/bin/bash
# room_count.sh [NAMES...]: triangles and seconds of every room, without a picture
cd "$(dirname "$0")"; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
one() { local t=$(date +%s); r=$(COUNT=1 PYTHONDONTWRITEBYTECODE=1 timeout 60 "$B" -b --factory-startup --python room_$1.py -- ../game/godot/models 2>&1 | grep -aE "BUILT [0-9]+ tris|GAIN|RATIO|Error" | head -3 | tr -d '\r' | tr '\n' ' '); echo "$1 ${r:-NOTHING} $(( $(date +%s) - t ))s"; }
export -f one; if [ $# = 0 ]; then set -- $(grep -lE "^R ?=|^R=" room_*.py | sed 's/room_//; s/\.py//'); fi
printf '%s\n' "$@" | xargs -P 8 -I{} bash -c 'one {}' | sort -t' ' -k3 -n -r
