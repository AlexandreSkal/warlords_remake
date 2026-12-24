---
id: T180
title: Test keys for the Runner, old units out of Unreal
status: review
implementer: claude
reviewer: claude
branch: claude/T180-runner-test-keys
depends_on: [T177]
area: [gameplay, art, hub]
scope: [unreal/**, art/models/dwarves/dwarf-runner/animation/**, art/pipeline/**, content/art/**, hub/test/**, tasks/**, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play L_TerrainLook in Unreal, press 1 and 2, move the Runners, and approve animation/get-up v001.
---

## Goal

Owner (2026-12-23): remove the old infantry and the skeletons; from now on
only units that pass our requirements enter. Open Unreal to test the Runners:
idle clips when still, the run when moving, 1 starts the attack, 2 dies and
after two seconds gets up and goes back to idle.

## Result

- Keys, clip, retired units and the rule: `unreal/NOTES.md`, "Test keys and
  retired units (T180)".
- The camera presets moved from 1 and 2 to 9 and 0.
- The clips were not updated by a second import; fixed in
  `import_light_unit.py`.

## Validation

- 9 Unreal automation tests pass; new: TestKeys, the stretch, `Action`, dead
  units are not pushed. They were written before the code, but not run
  against the old code, which has no such classes.
- `check_test_keys.py` in the game, with real key presses: all 15 checks ok.
- Hub: 225 tests pass; the new one failed while the old units were audited.
- `animation/verify.py` passes with GetUp.

## Known limits

- The keys are for testing; there is no combat or health.
- Checked by the implementer only; no independent reviewer ran.
