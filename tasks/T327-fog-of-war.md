---
id: T327
title: Fog of war
status: review
implementer: claude
reviewer: codex
branch: claude/T327-fog-of-war
depends_on: [T248]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Vision/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Hud/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarPlayerController*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/WarGameMode*, content/mechanics/sight.json, content/mechanics-map/vision.json, unreal/scripts/**, unreal/NOTES.md]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The player sees only what the own side sees: unknown land black, known land
dark without enemy units, seen land clear, as in WBC2.

## Context

Cards in `content/mechanics-map/vision.json`: sight by View (T248, 30, 31), fog,
cliffs hide their top (T248, 10), minimap. T272 (branch
`claude/T272-range-and-sight`, in review, NOT in main, another session) already
holds the WBC2 sight tables in `content/mechanics/sight.json` and
`UWarCombat::Sees`. Read it with `git show`; take its `sight.json` word for word
so that both merge, and do not take its range changes.

## Requirements

1. A `UWarSight` subsystem in `Game/Vision/`: a grid per side (seen now, known),
   worked out a few times a second on the server, asked by `Sees(Side, Body)` and
   `Sees(Side, Place)`.
2. Sight as decided; who stands below a cliff does not see its top, slopes do not
   block, buildings see by their level.
3. Enemy units out of sight are not drawn, not clickable, not targets of the
   player's orders and not heard. Enemy buildings and mines seen before stay as
   last seen. The view and the minimap show black, dark and clear, with a soft edge.
4. The computer plays as now; say in the card what it knows.
5. Options of the map address for tests and films (`?Fog=none`); existing check
   scripts keep working. After the match everything shows.

## Acceptance checks

- [x] Tests of radius, cliff, memory of buildings and click on the unseen failed before and pass after.
- [x] Pictures of the match, looked at.
- [x] Cost with 1,600 units measured.

## Implementer report

No independent reviewer or critic has run on this.

**Failing first** (stubs of `UWarSight`): `Vision.Radius`, `Cliff`, `Memory`, `Orders`
failed, for example "Expected 'what is not seen cannot be selected' to be true", "'its
panel tells what he saw' to be 600, but it was 500"; `RTSUnits.Renderer`: "in the fog of
war nothing of it is drawn: expected 0, was 1". The layout check of the minimap was
written after its bug was seen in a picture, not before the fix.

**After**: `build_and_test.sh Warlords`: 145 tests, all passed. `Vision.*` 4 of 4.
True clicks, all lines ok: `play_match.sh --fog` on L_Match and L_Westeros (6 each),
`--check` and `--hands` on both, `--level`, `--watch` (240 s), `check_hud.sh`,
`play_battle.sh 200 2 --run`. Not run: `check_voices.sh`.

**Open: a crash in another test.** Two of four long runs stopped in
`Computer.Patience` with a segmentation fault. The test keeps a pointer to the enemy
Citadel and reads it after the Citadel is gone (stack: the lambda of the test,
`GetOwner`). The fog is off in that test, and the same stop is in a T274 log of
2026-12-24, before this work. Not changed here.

**Cost**, 800 a side in the fight, two runs with fog: `Sight` 0.10 and 0.13 ms a frame
(worst 0.8 and 1.1), `Fog` 0.05 ms (worst 0.5). Frames with and without fog differ less
than two runs of the same kind (10.1 and 12.6 ms with, 14.3 and 15.8 without), as other
sessions used the machine: the cost on the graphics card is not known.

**Choices the owner may change**
- Sight counts from the edge of the body. A site sees as level 1.
- Cliff: steeper than 44 degrees, and the hidden ground more than 1.5 m above the eye.
  Buildings below a cliff do not see its top. Low ground behind a hill is seen.
- Known land keeps 34 % of its light (`DarkLight` in `WarSight.cpp`), a little paler.
- A building that fell unseen goes on standing until the player looks. A click on it
  finds only the ground.
- The panel of a remembered building says "As it was last seen".
- A player's attack order on a unit that goes out of sight becomes an advance to where
  it was. Units still pick their own targets by the combat rules (T272 is about that).
- Building on unknown land is allowed; the colour of the place in hand and the refusals
  can tell something of black land.
- No fog when only computers play, nor in `?Battle=`.
- The computer keeps its own older table (`view-range`) and knows every mine.
- Not for a second player over a network.

**After the merge**, in the primary checkout, from `unreal/`: `scripts/build_and_test.sh
Warlords`, then `scripts/headless.sh scripts/ue/make_fog.py`.

## Review
