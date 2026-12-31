---
id: T663
title: One map with every ground of the game - burning, swamp, snow, forest, grass, desert, golden forest, dead forest
status: review
implementer: claude      # session opened by the owner, 2026-12-30
reviewer: claude
branch: claude/T663-all-terrains-map
depends_on: [T146, T269, T659]
area: [art, gameplay, map]
scope: [unreal/scripts/**, unreal/NOTES.md, content/test-layouts.json, tasks/T663-*, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Start menu, key M until "All terrains", play, and say which grounds stay and which to redo
---

## Goal

Owner, 2026-12-30: "quero que vc crie um mapa com todos esses terrenos que teremos. Chao queimando. Pantano neve floresta normal Chao Gramado
deserto floresta meio amarrlada dos high elfs floresta morta dos dark elfs". One Unreal map with the eight grounds, which can be played, so
that the owner judges them before the campaign gets battlefields by climate.

## Requirements

1. `L_Terrains`, beside the other maps and without changing them: normal forest in the middle; grass, snow, golden forest, desert, burning
   ground, swamp and dead forest around it, joined by trails.
2. New: burning ground (crust, glowing cracks, moving lava, fire, smoke, sparks), golden trees between green ones (High Elves), bare trees
   with mist (Dark Elves), green swamp water with duckweed. The rest uses what the project has.
3. A match runs on it: two starts, mines as far for both sides, ways between them, lava and closed woods that nobody enters.
4. The start menu offers it, last in the list.
5. Everything is rebuilt by scripts; frame time in the range of the other maps.

## Implementer report

- New: `terrain/make_terrains.py` (layout) with `test_make_terrains.py`, `blender/dead_trees.py`, `ue/terrains_look.py` (materials),
  `ue/build_terrains.py` (level), `ue/terrains_ground.ush`, `ue/terrains_air_place.ush`, `ue/terrains_air_look.ush`. Changed:
  `play_match.sh` and `check_match.py` know the map; `content/test-layouts.json` offers it. How to rebuild: `unreal/NOTES.md`.
- `test_make_terrains.py`: 5 pass (written after the script, not before). `play_match.sh --check`: all ok - 0 of 2,904 trunks and lava
  posts can be walked over, 184 m between the starts (180 as the crow flies), pairs of mines as far for both sides (at worst 1.07 times).
- Frame time at 1920x1080: burning 8.9 ms, golden 11.3, swamp 9.7, dead forest 9.9, grass 12.1.
- Pictures: `unreal/captures/t663-lands.jpg`, `t663-whole.jpg`.
- No independent reviewer ran.
