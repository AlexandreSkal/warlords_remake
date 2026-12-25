#!/bin/sh
# All clips of the Daemon, checked and exported (T332). build.sh <dir of rig/body v002> <out dir>
# One Blender per clip, at the same time: about half a minute. Logs in <out dir>/*.log.
set -e; cd "$(dirname "$0")"; rig=$1; out=$2; mkdir -p "$out"
b() { blender -b --python-exit-code 1 "$@"; }
b -P make_clips.py -- "$rig" "$out" Idle > "$out/Idle.log" 2>&1
p=; for c in Walk Run Attack Death; do b -P make_clips.py -- "$rig" "$out" $c > "$out/$c.log" 2>&1 & p="$p $!"; done; for i in $p; do wait $i; done
b -P make_clips.py -- "$rig" "$out" join > "$out/join.log" 2>&1
b -P export.py -- "$out" > "$out/export.log" 2>&1
p=; for c in Idle Walk Run Attack Death; do b -P verify.py -- "$out" "$out"/A_Daemon_$c.fbx only=$c > "$out/verify-$c.log" 2>&1 & p="$p $!"; done; bad=0; for i in $p; do wait $i || bad=1; done
grep -hE '^(FAIL|RESULT|     )|Error' "$out"/verify-*.log || true; exit $bad
