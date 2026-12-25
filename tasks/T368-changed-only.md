---
id: T368
title: Work only for units that changed; rules spread over the frames
status: review
implementer: claude
reviewer: claude
branch: claude/T368-changed-only
depends_on: [T333]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/scripts/**, unreal/NOTES.md, content/knowledge/unreal-engine-dossier.md, content/mechanics-map/**, tasks/T368-changed-only.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on: owner
owner_action: Move a large group in a match and say whether it walks and fights smoothly; decide the next step for the march.
---

## Goal

Steps 4 and 5 of "Reaching 1,600 units at 60 frames a second" in
`content/knowledge/unreal-engine-dossier.md` (owner, 2026-12-25: "pode seguir
com os passos 4 e 5"):

4. Drawing, pushing apart and the screen work only for units that changed or
   are on screen, not for all 1,600 in every frame.
5. A step of the rules no longer lands whole on one frame in three.

## Context

- Before: T264 (cheaper rules), T271 (standing units sleep), T276 (own
  walking), T333 (the actor follows a few times a second).
- Measure with `unreal/scripts/time_battle.sh <dir> 800`, and
  `LOOK_MARCH="0 4000"` for a march. Other sessions use the machine, so only
  runs of one pair compare.

## Done

1. **Drawing** (`RTSUnitRenderer`): a unit whose place, turn, size and
   visibility did not change is skipped; its pieces are looked at once in
   eight frames for a mesh moved on it. The place comes from the record shared
   with the movement, not from a map lookup. The seen mark is set ten times a
   second.
2. **Map on the screen** (`SWarMap`, `WarHud::MapDots`): the dots are listed
   ten times a second and drawn as one element; before, two Slate boxes a body
   a frame.
3. **Rules** (`UWarMatch::OnPart`, `UWarCombat::Turn`): the combat of a step
   is played over the three frames of the step, a third of the bodies in each.
   `warlords.SpreadRules 0` plays it in one frame.
4. **Test battle** (`warlords.Battle`): large armies stay on the ground. 110
   of 1,600 units fell for ever before and were paid for in every measurement
   of 800 a side.

Notes: `unreal/NOTES.md`, "Work only for what changed, and a step over three
frames (T368)"; dossier steps 4 and 5.

## Checks

- `Warlords.RTSUnits.Renderer`, new check "three standing units, eight
  frames: each looked at once": failed with the old behaviour (24), passes (3).
- `Warlords.Game.Combat.Spread` (new): failed with the whole step in one frame
  ("a third of the units have their turn": 9, expected 3), passes.
- `Warlords.Game.Hud.Map`, new check of `MapDots`: written with the change,
  not seen failing.
- `unreal/scripts/build_and_test.sh`: "tests passed".
- `play_match.sh --hands`: a match with true clicks and keys, won and played
  again, "HUD DONE"; the map in its pictures shows the dots as before.

## Measured

1,600 units, quiet machine (load 2 to 4), 2026-12-25, mean / worst 5% of
frames, ms. Tables in `unreal/NOTES.md`.

- Fight: frame 10.0 / 12.8 on main, 9.2 / 11.9 after 1 and 2.
- March of all at once: frame 17.1 / 20.6 on main, 16.1 / 19.5 after 1 and 2.
- Spread off and on, units on the ground: march frame 17.6 / 25.8 to
  16.6 / 21.7; fight game thread 8.5 / 12.6 to 8.0 / 10.8.

A fight runs at about 100 frames a second. A march of all 1,600 at once runs
at 60 on average, its worst frames at 46.

## Not done

- The pushing apart still sorts all units (0.4 to 0.6 ms); health bars still
  project all bodies (under 0.1 ms).
- Only combat is spread; orders, missiles, buildings and sight run whole in
  the first frame of a step.
- Standing units that are pushed still move their actor in every frame. By
  the code this is about half of `Moves` in a march; not timed by itself.
- The 10-times-a-second seen mark has no test (it needs a player's view).
- Nobody watched a march or a fight on a screen.
- No independent reviewer ran.
