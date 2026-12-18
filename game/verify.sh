#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ${1:-} != --check-only ]]; then
    export PATH="$PATH:$HOME/.local/opt/warlords/venv/bin"
    make -C simulation test
    bridge/build.sh
fi
if [[ ! -s game/bin/libwarlords.so ]]; then
    echo "Missing game/bin/libwarlords.so. Run bridge/build.sh." >&2
    exit 1
fi
cmp content/prototype/scene.json game/bin/scene.json
diff -r content/balance/units game/bin/content/balance/units
diff -r content/mechanics game/bin/content/mechanics
game/smoke.sh
log=$(mktemp)
trap 'rm -f "$log"' EXIT
for test in build_check_test.gd visuals/preview_test.gd scenario_test.gd controls_test.gd economy_test.gd health_bar_test.gd panel_test.gd minimap_test.gd fog_test.gd groups_test.gd waypoints_test.gd camera_test.gd crowd_test.gd match_test.gd daynight_test.gd elevation_test.gd start_screen_test.gd menu_test.gd classic_ui_test.gd; do
    timeout 30 godot --headless --path game --script "$test" 2>&1 | tee "$log"
    if grep -q 'ERROR:' "$log"; then exit 1; fi
done
echo "Simulation and desktop checks passed"
