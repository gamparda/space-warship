#!/bin/bash
# room_audit.sh [NAMES...]: everything in the rooms that flickers, is half hidden or ends in the air (room_audit.py); FACTS=dir also writes where the screens are
cd "$(dirname "$0")"; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
one() { py=room_$1.py
  case $1 in deck[0-9]) export DECK=${1#deck}; py=room_deck.py;; deckd[0-9]) export PLAN=_dd DECK=${1#deckd}; py=room_deck.py;; deck??_[0-9]) export PLAN=_${1:4:2} DECK=${1##*_}; py=room_deck.py;; stairs_??) export PLAN=_${1#stairs_}; py=room_stairs.py;; *_dd|*_ca|*_sn) export PLAN=_${1##*_};; esac
  AUDIT=1 PYTHONDONTWRITEBYTECODE=1 timeout 200 "$B" -b --factory-startup --python $py -- "$(cygpath -m "$PWD/../game/godot/models")" 2>&1 | grep -aE "^AUDIT|^SETTLED|Error|^  File" | tr -d '\r' || echo "NOTHING $1"; }
export -f one; printf '%s\n' "$@" | xargs -P ${JOBS:-8} -I{} bash -c 'one {}'
