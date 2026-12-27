#!/bin/sh
# Renders and films of all clips, side by side (T559, T565): films.sh <out dir of build.sh> <renders dir> [<clip> ...]
set -e; cd "$(dirname "$0")"; out=$1; to=$2; shift 2; [ $# -gt 0 ] || set -- Idle Walk Run Attack Death Burst; p=
b() { nice blender -b "$out/titan-clips.blend" -t 3 -P "$@" > /dev/null 2>&1 & p="$p $!"; }
for c in "$@"; do for v in -90,8 -45,38; do
  if [ $c = Burst ]; then for m in scene light; do for f in "1 29" "30 58"; do b orb.py -- "$to" $v $m frames=$(seq -s, $f); done; done; else b render.py -- "$to" $c $v; fi
done; done; for i in $p; do wait $i; done
case " $* " in *" Burst "*) python3 orb_film.py "$to";; esac
p=; for c in "$@"; do python3 film.py "$out" "$to" $c & p="$p $!"; done; for i in $p; do wait $i; done
