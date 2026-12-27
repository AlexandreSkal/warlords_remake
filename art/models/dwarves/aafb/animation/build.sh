#!/bin/sh
# Clips of the Firebat, exported and checked (T541; from the Dragon, T510): build.sh <dir of rig/body v002> <out dir>. Logs in <out dir>/*.log.
set -e; cd "$(dirname "$0")"; rig=$1; out=$2; mkdir -p "$out"; b() { nice blender -b --factory-startup -t 4 --python-exit-code 1 "$@"; }
b -P make_clips.py -- "$rig" "$out" > "$out/make.log" 2>&1; b -P export.py -- "$out" > "$out/export.log" 2>&1
p=; for c in Idle Walk Run Attack Death Burst; do b -P verify.py -- "$out" $c > "$out/verify-$c.log" 2>&1 & p="$p $!"; done; bad=0; for i in $p; do wait $i || bad=1; done
grep -hE '^(FAIL|RESULT|     )|Error' "$out"/verify-*.log || true; exit $bad
