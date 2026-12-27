---
id: T530
title: A panel in the match to try the size of the bases and the camera angle
status: done
implementer: claude
reviewer: claude
branch: claude/T530-size-panel
depends_on: [T420]
area: [gameplay]
scope: [unreal/**, content/mechanics/building-scale.json, content/mechanics-map/**, art/pipeline/README.md, tasks/T530-size-panel.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27): the bases are still a little large beside the units. Leave them as they are (100%) and
give a pop-up where their size is changed, as to 80%, and the camera switched between 32 and 38 degrees, to find
the right proportion.

## Requirements

1. F10, and a button of the pause menu, open a panel beside the view; the match goes on under it.
2. Camera 32 or 38 degrees, by button and by key (F7).
3. Size of all buildings and mines in percent of `cell-cm` (50 to 120, steps of 5), by buttons and by - and =;
   0 is 100% again. What stands changes at once, with its footprint: what blocks the way is what is seen.
4. Both are remembered for the next match. Unattended runs neither read nor write them.
5. `content/mechanics/building-scale.json` stays at 125 until the owner names a percentage.

## Acceptance checks

- [x] A test that failed before the change and passes after it.
- [x] All `Warlords.Game` tests pass.
- [x] Pictures of a base at 100% and 80%, by real clicks and keys.

## Implementer report

- `War::BuildPercent` multiplies `cell-cm`; `UWarBuildings::Resize` changes what stands: models, walls, nav mesh, mines,
  what the fog remembers. Units a wall closes in on step out of it. `FWarBuildingPlan` works its cells out again.
- The panel is `SWarScreen::TryPanel`; choices are kept in GameUserSettings (`BuildCell` in cm, `Camera`), never by unattended runs.
- Red first, with `Resize` switched off: `Buildings.Resize`, `Buildings.Way` and `Hud.Screen.Try` failed. After: 163 tests of
  `Warlords.Game` and 13 of `Warlords.RTS*` pass.
- True clicks and keys through `check_hud.sh`, and two runs one after the other to see that the choices are kept (the camera
  was not at first; `AWarCameraPawn::BeginPlay` reads it now). Pictures: `~/Projects/warlords-media/tests/t530/`.
- Known: each building shrinks around its own middle, so a base that stands gets wider gaps; one built at the new size is
  close as before. Made larger again, buildings placed at a smaller size may overlap. How far apart the computer builds is
  in metres and does not follow. Not for matches over a network.

- The owner chose 80% (2026-12-27): `cell-cm` 125 -> 100, which is 100% from now on. The kept choice is in cm, so the 80%
  the owner had saved does not count twice; the panel goes to 130% so that the old size can still be seen. `Economy.Convert`
  and `Economy.Way` had lengths written for the old mines; they are worked out from the cell now.

## Review

Own review only; no independent critic ran.
