#!/usr/bin/env bash
# Hear the unit voices of a match (T282): true clicks on L_TerrainLook select
# and order units, the sound of the game is recorded through an output of its
# own (nothing is heard in the room), and each line the game says it spoke is
# looked for in the recording.
#   check_voices.sh <out-dir>
#   check_voices.sh --music <out-dir>   the music and the hero over it (T556), with the panel F10 in pictures
#   check_voices.sh --attack <out-dir>  two armies of 100 in the open, with music and voices (T589): levels, and whether anything is cut
# Needs the voices imported: ue/import_voices.py, and for --music ue/import_music.py.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
engine="${UE_ROOT:-$HOME/UnrealEngine/UE_5.9}"
# Waits for free memory first, 75 when there is none ("Memory of the PC" in agents/README.md).
[ -n "${WARLORDS_RAM_HELD:-}" ] || exec "$here/../../agents/with-ram.py" "${WARLORDS_RAM:-unreal}" -- "$here/$(basename "$0")" "$@"
volume="warlords.MusicVolume 0, " check=check_voices.py
if [ "$1" = "--music" ]; then shift; volume="" check=check_music.py; export HUD_STEPS="$here/check_music.steps"; fi
map="/Game/Warlords/Maps/L_TerrainLook?game=/Script/WarlordsSpike.WarGameMode?Hero=none"
if [ "$1" = "--attack" ]; then
  shift; volume="${ATTACK_ONLY:+warlords.MusicVolume 0, warlords.VoiceVolume 0, }" check=check_attack.py; export HUD_STEPS="$here/check_attack.steps"
  map="/Game/Warlords/Maps/L_Field?Battle=${ARMY:-100}?Armies=2"
fi
mkdir -p "$1"
out="$(realpath "$1")"
log="$out/game.log"
sink="warlords_check_$$"
module="$(pactl load-module module-null-sink sink_name="$sink" sink_properties=device.description=WarlordsCheck)"
parec -d "$sink.monitor" --format=s16le --rate=44100 --channels=1 > "$out/heard.raw" &
recorder=$!
# The game opens the default output by its name, before the map is there; its
# sound is moved to ours as soon as it is seen, long before the first line.
mover() {
  for _ in $(seq 400); do
    id="$(pactl -f json list sink-inputs | python3 -c '
import json, os, sys
for each in json.load(sys.stdin):
    pid = each["properties"].get("application.process.id", "0")
    try: ours = os.environ["VOICE_SINK"].encode() in open(f"/proc/{pid}/environ", "rb").read()
    except OSError: ours = False
    if ours: print(each["index"])')"
    if [ -n "$id" ]; then for each in $id; do pactl move-sink-input "$each" "$sink"; done; echo "sound moved"; return; fi
    sleep 0.2
  done
  echo "the game opened no sound"
}
export VOICE_SINK="$sink"
mover &
moving=$!
trap 'kill "$recorder" "$moving" 2>/dev/null || true; pactl unload-module "$module"' EXIT
# In real time, not -benchmark: a sound takes its own time. Without a window the
# game has no focus, and an unfocused game is silent unless told otherwise.
HUD_OUT="$out" HUD_VOICE=1 SDL_AUDIO_DRIVER=pulseaudio SDL_AUDIODRIVER=pulseaudio \
  timeout "${VOICE_TIMEOUT:-300}" "$engine/Engine/Binaries/Linux/UnrealEditor" "$here/../WarlordsSpike/WarlordsSpike.uproject" \
  "$map" -game -vulkan -RenderOffscreen -unattended -WarSky=fine -nosplash \
  -ResX=1280 -ResY=720 -ForceRes "-ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0" -LogCmds="LogWar Verbose" \
  -ExecCmds="t.MaxFPS 30, ${volume}py $here/ue/check_hud.py" > "$log" 2>&1 || true
kill "$recorder" 2>/dev/null || true
grep -aE 'LogWar: .*(HUD|Voice of|Music:|.*sounds of a fight)|LogPython: (HUD|Error|Trace)|LogAudio.*(Error|Warning)' "$log" | sed 's/^\[[^]]*\]\[[^]]*\]//' | cut -c1-200
grep -aq 'HUD DONE' "$log" && ! grep -aq 'HUD FAIL' "$log" || { echo "the game did not come to its end; log: $log"; exit 1; }
python3 "$here/$check" "$log" "$out/heard.raw"
