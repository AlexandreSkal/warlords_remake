#!/bin/sh
# Renders and films of all clips, side by side (T559): films.sh <out dir of build.sh> <renders dir>
set -e; cd "$(dirname "$0")"; p=
for c in Idle Walk Run Attack Death Burst; do for v in -90,8 -45,38; do nice blender -b "$1/titan-clips.blend" -t 3 -P render.py -- "$2" $c $v > /dev/null 2>&1 & p="$p $!"; done; done; for i in $p; do wait $i; done
p=; for c in Idle Walk Run Attack Death Burst; do python3 film.py "$1" "$2" $c & p="$p $!"; done; for i in $p; do wait $i; done
