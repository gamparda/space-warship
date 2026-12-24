#!/bin/bash
# room_run.sh NAME [PREVIEWDIR]: photographs ship/room_NAME.py. At most two at a time on this computer; the others wait their turn.
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; D=$(cygpath -m "${2:-$TEMP/room_look}"); mkdir -p "$D"; L="$TEMP/room_locks"; mkdir -p "$L"; S=""
for t in $(seq 1 280); do for k in 1 2; do if mkdir "$L/$k" 2>/dev/null; then S=$k; break 2; fi; done; sleep 2; done
[ -z "$S" ] && { echo "no turn within 9 minutes"; exit 1; }
trap 'rmdir "$L/$S"' EXIT
LOOK="$D/$1" PYTHONDONTWRITEBYTECODE=1 timeout 170 "$B" -b --factory-startup --python "room_$1.py" -- ../game/godot/models 2>&1 | grep -E "BUILT|LOOKED|Error|line [0-9]|Traceback"
