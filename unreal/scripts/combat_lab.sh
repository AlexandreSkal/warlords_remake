#!/usr/bin/env bash
# Run from a built checkout. Keep raw evidence outside git.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
root=${LAB_OUT:-$HOME/Projects/warlords-media/combat-lab}
if (( $# == 0 )); then set -- line ranks giant flank siege retreat; fi
for scene in "$@"; do
  case "$scene" in
    line) wide=72; length=360 ;;
    ranks) wide=64; length=315 ;;
    giant) wide=38; length=240 ;;
    felled) wide=38; length=360 ;;
    flank) wide=62; length=270 ;;
    siege) wide=76; length=330 ;;
    retreat) wide=54; length=$'120\nlab withdraw\n150' ;;
    *) exit 2 ;;
  esac
  out="$root/$scene"
  mkdir -p "$out"
  if [[ -e "$out/fight-0001.png" ]]; then echo "Use a fresh LAB_OUT for a new take" >&2; exit 1; fi
  printf 'move 960 500\n45\nhide\nover 0 0\nwide %s\n20\nlab %s\nfilm fight\n%s\nfilm off\n8\n' "${LAB_WIDE:-$wide}" "$scene" "$length" > "$out/steps"
  HUD_STEPS="$out/steps" UE_LOG="$out/ue.log" MATCH_OPTIONS='?Fog=none?CombatLab=1' MATCH_MAP=L_Field MATCH_FPS=${LAB_FPS:-15} MATCH_RES=1600x900 \
    "$here/play_match.sh" --steps "$out" -WarSeed=1 -CombatLab > "$out/run.log" 2>&1
  python "$here/combat_lab.py" "$out"
done
