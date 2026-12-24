---
id: T230
title: Ground, light and team colour after War for Westeros, and all finished dwarfs on the map
status: review
implementer: claude
reviewer: claude
branch: claude/T230-westeros-ground
depends_on: [T178, T215, T217, T218, T219]
area: [art, gameplay]
scope: [unreal/**, content/art/unreal-units.json, content/art/dwarves/**, tasks/T230-westeros-ground.md, tasks/T178-dense-forests.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook in the T230 worktree and say if ground, shadows, blue and the six dwarf groups are right
---

## Goal

Owner (2026-12-24), after testing T178: the colour of the ground in War for
Westeros is much better worked and its shadows look better; take many
references and do the same. The ground may stand still, grass need not move.
Remove the houses and the cherry trees, keep only the dwarf base. Put a group
on the map for every dwarf unit that is ready. The blue of the units is too
strong; use calmer, pastel colours.

## Acceptance checks

- [x] References measured (colour, contrast, shadow depth) and ours compared
      with the same script; ours lands in their range.
- [x] No houses, no cherry trees; the Citadel stays.
- [x] Grass stands still.
- [x] Crossbow, Smith, RuneLord and Lord inside the standard, audited, 20 of
      each on the map; they walk, attack and die.
- [x] Team colour is one setting, calmer than before, without new textures.
- [x] Frame time not worse than before (11.4 ms at the start view, 40 units).
- [x] Unreal automation tests pass; `check_move.py` passes.

## Results

- References: eight Steam screenshots, the reveal trailer and an 80.lv
  interview. Values in `unreal/NOTES.md`. Saturation, shadow depth and patch
  contrast moved into their range; patch contrast is just above the north's.
- 120 units on the map: Runner, Infantry, Crossbow, Smith, RuneLord, Lord.
  The animations of the last four still wait for the owner in the Hub, so
  their art steps are not marked. The Berserker has no clips yet and stays out.
- Frame time at the start view: 10.5 ms with 120 units, 11.4 ms before with 40.
- Automation tests 10 of 10, Hub tests 250 of 250, `check_light_unit.py` and
  `check_test_keys.py` pass for the four new units, `check_move.py` passes.
  Its wood point moved: a trail is now wide enough to stand near the old one.
- No independent reviewer ran.
