#!/bin/bash
# room_bake.sh [NAMES...]: light and export of the rooms, three at a time; a room whose light map is newer than its script is left alone (FORCE=1 bakes it anyway). LM=2048 SPP=448
cd "$(dirname "$0")"; export B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" L="${LOG:-/tmp}"
one() { t=../game/godot/textures/interior_$1.png; [ -z "$FORCE" ] && [ "$t" -nt room_$1.py ] && [ "$t" -nt room_dress.py ] && { echo "$1 is up to date"; return; }
  if grep -qw "$1" room_fine.txt; then f=4096 s=320; else f=2048 s=448; fi          # wide rooms (room_fine.txt) need a finer map: with 2048 one point would cover more than 2.5 cm
  py=room_$1.py; case $1 in deck[0-9]) export DECK=${1#deck}; py=room_deck.py; f=4096 s=512;; esac          # the passages of a deck: one script for all five
  case $1 in deckd[0-9]) export PLAN=_dd DECK=${1#deckd}; py=room_deck.py; f=4096 s=512;; stairs_dd) export PLAN=_dd; py=room_stairs.py;; *_dd) export PLAN=_dd;; esac          # the destroyer (plan_dd.py)
  case $1 in deck??_[0-9]) export PLAN=_${1:4:2} DECK=${1##*_}; py=room_deck.py; f=4096 s=512;; stairs_ca|stairs_sn|stairs_cv|stairs_st) export PLAN=_${1#stairs_}; py=room_stairs.py;; *_ca|*_sn) export PLAN=_${1##*_};; esac          # cruiser, sniper
  LM=${LM:-$f} SPP=${SPP:-$s} PYTHONDONTWRITEBYTECODE=1 timeout 2700 "$B" -b --factory-startup --python $py -- "$(cygpath -m "$PWD/../game/godot/models")" > "$L/bake_$1.log" 2>&1; [ -n "$KEEP" ] && cp ../game/godot/models/interior_$1.glb "$KEEP/"; python room_matter.py $1; python glb_planes.py --fix $1 | grep places; grep -aE "DONE|Error" "$L/bake_$1.log" | cut -c1-160 | tail -2; }
export -f one; [ $# = 0 ] && set -- $(python -c "import json;print(*[k for k in json.load(open('room_facts.json',encoding='utf8')) if k!='wc'])" | tr -d '\r')
printf '%s\n' "$@" | xargs -P ${JOBS:-2} -I{} bash -c 'one {}'
