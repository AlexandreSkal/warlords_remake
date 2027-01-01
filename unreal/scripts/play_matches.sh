#!/usr/bin/env bash
# Let the computer play whole matches against itself, without a window or the
# graphics card, and keep their records for the Hub (/production/matches).
#   play_matches.sh <how many> [name of the batch]
# FIRST_SEED (1): each match has its own seed, from this one on.
# LONGEST (5400): seconds of play after which a match ends without a winner.
# LEVELS ("emperor squire"): the levels of both sides; without it they have none.
# SETUP (0): set-up points of both sides, 0 to 50 (T729).
# JOBS (1): matches at the same time; each takes about 4 GB of memory.
# MATCH_MAP (L_Match): the map, such as L_Westeros.
# MATCHES_DIR: where the records go (warlords-media/matches beside the checkout).
# Build first: build_and_test.sh, and the map as told in ue/build_match_map.py.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$here/../WarlordsSpike/WarlordsSpike.uproject"
many="${1:?how many matches?}"
batch="${2:-$(date +%Y%m%d-%H%M)}"
[[ "$many" =~ ^[1-9][0-9]*$ ]] || { echo "how many matches? a number"; exit 1; }
[[ "$batch" =~ ^[A-Za-z0-9._-]+$ ]] || { echo "the name of a batch has letters, digits, dots and dashes"; exit 1; }
map="${MATCH_MAP:-L_Match}"
[ -f "$here/../WarlordsSpike/Content/Warlords/Maps/$map.umap" ] || { echo "no $map yet: see unreal/NOTES.md"; exit 1; }
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-$((4 * ${JOBS:-1}))}" -- "$here/$(basename "$0")" "$@"
out="${MATCHES_DIR:-$here/../../../warlords-media/matches}"
mkdir -p "$out/logs"
out="$(realpath "$out")"
build="$(git -C "$here" rev-parse --short HEAD)"
git -C "$here" diff --quiet HEAD -- ../WarlordsSpike/Source ../../content || build="$build+"
read -r one two <<< "${LEVELS:-}" || true
levels="${one:+?Level1=$one}${two:+?Level2=$two}${SETUP:+?Setup=$SETUP}"
export engine project map out batch build here levels
one() {
  seed="$1"; log="$out/logs/$batch-$seed.log"
  code=0
  timeout "${MATCH_TIMEOUT:-3600}" "$engine/Engine/Binaries/Linux/UnrealEditor-Cmd" "$project" "/Game/Warlords/Maps/$map?Computers=1?Hero=none$levels" \
    -game -nullrhi -unattended -nosplash -nosound -benchmark -fps=20 -stdout \
    -WarSeed="$seed" -WarRecord="$out" -WarBatch="$batch" -WarBuild="$build" -WarLongest="${LONGEST:-5400}" -WarQuit > "$log" 2>&1 || code=$?
  end="$(grep -aoE 'The match is over: .*' "$log" | tail -1 || true)"
  if ! grep -aq 'The record of this match: /' "$log"; then end="BROKEN (exit $code), see $log"; bad=1; fi
  echo "seed $seed: ${end:-no winner in time}"
  if [ -z "${bad:-}" ]; then rm "$log"; else return 1; fi
}
export -f one
first="${FIRST_SEED:-1}"
seq "$first" $((first + many - 1)) | xargs -P "${JOBS:-1}" -I{} bash -c 'set -uo pipefail; one {}' || { echo "batch $batch: some matches broke"; exit 1; }
echo "batch $batch: $many matches in $out"
