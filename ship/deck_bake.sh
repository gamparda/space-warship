#!/bin/bash
# deck_bake.sh [0 1 2 3 4 stairs lift wc]: passages (0 = 5th deck), stair tower, lift and wash room; two at a time
cd "$(dirname "$0")"; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" L="${LOG:-/tmp}" O="$(cygpath -m "$PWD/../game/godot/models")"
one() { [ -z "$FORCE" ] && [ $1 != wc ] && [ $1 != reactor ] && { n=$1; case $n in [0-4]) n=deck$n;; esac; [ ../game/godot/textures/interior_$n.png -nt deck_bake.stamp ] && { echo "$1 is up to date"; return; }; }; [ $1 = reactor ] && { ROOM=Reactor timeout 3000 "$B" -b --factory-startup --python interior.py -- "$O" > "$L/deck_reactor.log" 2>&1; grep -aE "SEEN|DONE|Error" "$L/deck_reactor.log" | cut -c1-120; return; }; case $1 in [0-4]) s=room_deck.py; export DECK=$1 LM=${LM:-4096} SPP=${SPP:-320};; *) s=room_$1.py; export LM=2048 SPP=${SPP:-600};; esac
  PYTHONDONTWRITEBYTECODE=1 timeout 3000 "$B" -b --factory-startup --python $s -- "$O" > "$L/deck_$1.log" 2>&1; grep -aE "SEEN|PACKED|filled|DONE|Error" "$L/deck_$1.log" | cut -c1-120; }
export -f one; [ $# = 0 ] && set -- 2 1 0 3 4 stairs lift wc reactor
printf '%s\n' "$@" | xargs -P ${JOBS:-2} -I{} bash -c 'one {}'
