#!/bin/sh
# Clips of the Giant Bat, exported and checked with the scripts of the Firebat: build.sh <dir with giant-bat.blend> <out dir>. Logs in <out dir>/*.log.
set -e; cd "$(dirname "$0")"; rig=$1; out=$2; fb=../../../dwarves/aafb/animation; mkdir -p "$out"; b() { nice blender -b --factory-startup -t 2 --python-exit-code 1 "$@"; }
b -P make_clips.py -- "$rig" "$out" > "$out/make.log" 2>&1; b -P $fb/export.py -- "$out" giant-bat GiantBat > "$out/export.log" 2>&1
p=; for c in Idle Walk Run Attack Death; do b -P $fb/verify.py -- "$out" $c giant-bat GiantBat > "$out/verify-$c.log" 2>&1 & p="$p $!"; done; bad=0; for i in $p; do wait $i || bad=1; done
grep -hE '^(FAIL|RESULT|     )|Error' "$out"/verify-*.log || true; exit $bad
