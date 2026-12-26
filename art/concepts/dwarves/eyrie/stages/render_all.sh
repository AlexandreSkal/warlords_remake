#!/usr/bin/env bash
# Every picture of the sides, stages and levels: render_all.sh <work> <out_dir> <warlords-media> [jobs at a time] [threads each]
# Pieces of the solids first (work/p1, p2, p3; those of T428 can be copied there), then the pictures. A job whose last
# picture is there is not done again; empty <work> after a change of the scripts. About 2 GB for each job.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); work=$1 out=$2 media=$3 jobs=${4:-3} threads=${5:-10}
b="nice blender -b --factory-startup --python-exit-code 1"
for l in 1 2 3; do
  mkdir -p "$work/p$l"
  for part in rock nests stones stock; do
    [ -f "$work/p$l/$part.blend" ] || [ "$l$part" = 2stock ] || [ "$l$part" = 3stock ] ||
      echo "$b -P $here/../character/eyrie.py -- build $l $work/p$l $part > $work/p$l/$part.txt 2>&1 || { echo FAILED $l $part; exit 255; }"
  done
done | xargs -r -P 3 -d '\n' -n 1 bash -c
job() { [ -f "$work/$1/${2##*,}.png" ] || echo "mkdir -p $work/$1; $b -t $threads -P $here/stages.py -- $1 $2 $work/$1 $media $work $3 > $work/$1/log-${2%%,*}.txt 2>&1 || { echo FAILED $1 $2; exit 255; }"; }
f=flat-front,flat-left,flat-back,flat-right
{ job 3 front,left 1; job 3 back,right 1  # level 1 whole before the others, so that it can go to the Hub first
  for s in 1 2; do job $s game 1; job $s high,rear 1; job $s front,left 1; job $s back,right 1; job $s $f .5; done
  for s in level-2 level-3; do job $s front,left 1; job $s back,right 1; done; } | xargs -r -P "$jobs" -d '\n' -n 1 bash -c
white() { magick "$1" -background white -alpha remove -alpha off "$2"; }
for s in 1 2 3 level-2 level-3; do
  case $s in 3) v=$out/views-body;; level*) v=$out/views-$s;; *) v=$out/views-stage-$s;; esac
  mkdir -p "$v"
  for side in front left back right; do white "$work/$s/$side.png" "$v/$side.png"; done
  case $s in 1|2) ;; *) continue;; esac
  c=$out/concept-stage-$s; mkdir -p "$c"
  magick "$work/$s/high.png" "$work/$s/rear.png" -background white -alpha remove -alpha off +append "$c/sheet.png"
  magick "$work/$s/game.png" -alpha off "$c/in-game.png"
done
python3 "$here/check_sides.py" "$work"
