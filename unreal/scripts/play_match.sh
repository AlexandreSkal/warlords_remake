#!/usr/bin/env bash
# Play a match, Dwarves against the computer, on L_Match or, with
# MATCH_MAP=L_Westeros before the command, on another map.
#   play_match.sh                    in a window, from the start menu (T330)
#   play_match.sh --check <out-dir>  without one: checks the starts, the way
#     between them and the nav mesh around a new building, and takes pictures
#   play_match.sh --hands <out-dir>  without one: true clicks and keys place a
#     building near each start, win, and play again
#   play_match.sh --fog <out-dir>    without one: true clicks in the fog of war,
#     on an enemy unseen, seen and gone, and on a building that is remembered
#   play_match.sh --level <out-dir>  without one: a true click chooses the level
#     of the computer, wins, and is asked again
#   play_match.sh --menu <out-dir>   without one: true clicks and keys in the
#     start menu open a test and build a base there at one click each
#   play_match.sh --campaign <out-dir>  without one: true clicks and keys on the map of Etheria
#     attack two provinces, win one battle and lose the other, with pictures (T659)
#   play_match.sh --build <out-dir>  without one: keys and a true click build
#     BUILD="tower W T" (its id and keys) in a match, with pictures and a film;
#     BUILD_NEEDS=citadel puts one there first, for what cannot be built without it
#     ("citadel 2": one of level 2)
#   play_match.sh --raise <out-dir>  without one: a Citadel from level 1 to 5 by its key and
#     its button, each level cancelled once; pictures and films (RAISE_QUICK=1: only pictures;
#     RAISE_FROM=4 RAISE_TO=5: only these levels, to run a few side by side;
#     RAISE_TYPE=eyrie RAISE_NAME=Eyrie: another building, beside a Citadel of level 5)
#   play_match.sh --steps <out-dir>  without one: the clicks, keys, pictures and films of
#     the file in HUD_STEPS (words: ue/check_hud.py); MATCH_OPTIONS adds options of the map, MATCH_HERO=WarlordsHeroCheck plays with the hero --hands left, MATCH_FPS (20) the frames of a second,
#     MATCH_RES (1920x1080) the size of the screen
#   play_match.sh --watch <out-dir>  without one: the computer plays both sides
#     to its end or for MATCH_SECONDS of play (3600); tells what they do.
#     MATCH_LEVELS="emperor squire" gives them levels
# Build it first: build_and_test.sh Warlords.Game, and the map as told in
# ue/build_match_map.py, ue/build_westeros.py or ue/build_terrains.py. More arguments go to the game.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
project="$here/../WarlordsSpike/WarlordsSpike.uproject"
name="${MATCH_MAP:-L_Match}"
map=/Game/Warlords/Maps/$name
case "$name" in L_Westeros) MATCH_DATA=Westeros/map ;; L_Terrains) MATCH_DATA=Terrains ;; *) MATCH_DATA=Match ;; esac
export MATCH_DATA # in SourceArt: where the scripts read the starts and mines
[ -f "$here/../WarlordsSpike/Content/Warlords/Maps/$name.umap" ] || { echo "no $name yet: see unreal/NOTES.md"; exit 1; }
if [[ ! "${1:-}" =~ ^--(check|hands|fog|level|menu|campaign|build|raise|steps|watch)$ ]]; then
  exec "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map" -game -vulkan -windowed -ResX=1920 -ResY=1080 -nosplash "$@"
fi
[ -n "${2:-}" ] || { echo "$1 needs a folder for the pictures"; exit 1; }
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-unreal}" -- "$here/$(basename "$0")" "$@"
log="${UE_LOG:-/tmp/claude-1000/ue_match.log}"
mkdir -p "$2"
MATCH_OUT="$(realpath "$2")"
export MATCH_OUT
check=check_match.py
# No computer plays during the checks, so that nothing moves by itself.
computers="?Computers=3?Hero=${MATCH_HERO:-none}" # nor is the player's own hero touched
[ "$1" = "--check" ] && computers+='?Fog=none' # its pictures are of the map
[ "$1" = "--check" ] || [ "$1" = "--fog" ] || [ "$1" = "--build" ] || [ "$1" = "--raise" ] && set -- "$@" -WarSeed=1 # the towers stand where they do not cross the ways it measures
if [ "$1" = "--watch" ]; then computers='?Computers=1?Hero=none'; check=watch_match.py
  read -r one two <<< "${MATCH_LEVELS:-}" || true
  computers+="${one:+?Level1=$one}${two:+?Level2=$two}"; fi
if [ "$1" = "--level" ]; then computers='?Hero=none'; check=check_hud.py; export HUD_LEVEL=1 HUD_OUT="$MATCH_OUT"; fi
if [ "$1" = "--fog" ]; then check=check_hud.py; export HUD_FOG="${FOG_WAY:--62 23}" HUD_OUT="$MATCH_OUT"; fi
if [ "$1" = "--build" ]; then check=check_hud.py; export HUD_BUILD="${BUILD:-tower W T}" HUD_OUT="$MATCH_OUT"; fi
if [ "$1" = "--raise" ]; then check=check_hud.py; export HUD_RAISE=1 HUD_OUT="$MATCH_OUT"; fi
if [ "$1" = "--menu" ]; then computers='?Menu=1'; check=check_hud.py; export HUD_MENU=1 HUD_OUT="$MATCH_OUT"; fi
if [ "$1" = "--campaign" ]; then
  computers='?Menu=1'; check=check_hud.py; export HUD_CAMPAIGN=1 HUD_OUT="$MATCH_OUT"
  rm -f "$here/../WarlordsSpike/Saved/CampaignOfChecks.json"; fi
if [ "$1" = "--steps" ]; then
  : "${HUD_STEPS:?the file with the steps}"; HUD_STEPS="$(realpath "$HUD_STEPS")"; check=check_hud.py
  computers+="${MATCH_OPTIONS:-}"; export HUD_STEPS HUD_OUT="$MATCH_OUT"; fi
if [ "$1" = "--hands" ]; then
  # A saved hero of its own, new each time: play again must show what he learned.
  computers='?Computers=3?Hero=WarlordsHeroCheck'
  rm -f "$here/../WarlordsSpike/Saved/SaveGames/WarlordsHeroCheck.sav"
  check=check_hud.py; export HUD_MATCH=1 HUD_OUT="$MATCH_OUT"; fi
sky=-WarSky=fine; [ "$1" = "--watch" ] && sky="" # no rain by chance in the pictures
size="${MATCH_RES:-1920x1080}"
export MATCH_LOG="$log" # the script reads there that the match is over
timeout "${MATCH_TIMEOUT:-900}" "$engine/Engine/Binaries/Linux/UnrealEditor" "$project" "$map$computers" -game -vulkan -RenderOffscreen \
  $sky -unattended -nosplash -nosound -ResX="${size%x*}" -ResY="${size#*x}" -ForceRes -benchmark -fps="${MATCH_FPS:-20}" "${@:3}" \
  -ExecCmds="py $here/ue/$check" > "$log" 2>&1 || true
grep -aE 'LogPython: (MATCH|HUD|Error|Trace)|Traceback|LogWar: |LogPython: Error' "$log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | tail -${MATCH_LINES:-120}
grep -aqE '(MATCH|HUD) DONE' "$log" && ! grep -aqE '(MATCH|HUD) FAIL' "$log"
