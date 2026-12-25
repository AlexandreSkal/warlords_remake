---
id: T324
title: The other Dwarves run with the Sprint clip, and the art rule follows the WBC2 speeds
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T324-sprint-for-dwarves
depends_on: [T248]
area: [art, hub]
scope: [art/models/dwarves/**, art/pipeline/**, content/art/unit-standard.json, content/art/unreal-units.json, hub/**, unreal/units/**, unreal/scripts/ue/**, unreal/NOTES.md, content/mechanics-map/control.json]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Infantry, Crossbow, Smith, RuneLord and Lord move with a clip that fits the
speed the game gives them (owner, 2026-12-25: the Runner's sprint may be used).

## Context

The match walks at `content/mechanics/move-speed.json` (2 m a cell: Speed 4 is
3.3 m/s, T259), but the art rule still says 50 cm/s a point
(`cmPerSpeed` in `content/art/unit-standard.json`), so the Hub calls a jog of
208 cm/s right while it plays 1.6 times too fast. The Runner's Sprint covers
411 cm/s. All share the humanoid skeleton. The Dwarf Lord stands for the Hero,
who is faster (Speed 10: 4.7 m/s).

## Requirements

1. The art rule, the Hub check and page, the `verify.py` scripts and
   `art/pipeline/README.md` take the speed from `move-speed.json`; no second table.
2. Each of the five gets a Sprint made from the Runner's clip, with its own gear
   held rightly (hammers, crossbow, shield, poleaxe, staff). Walk and Jog stay.
   The clip nearest to the unit's speed plays, at 0.75 to 1.5 times.
3. New clips are in the Hub as versions in review; the owner looks at them.
4. The Berserker and other units not in Unreal: only report what does not fit.
5. The Unreal import is by script and repeatable in the primary checkout.

## Acceptance checks

- [ ] A Hub test failed before the change and passes after it.
- [ ] `verify.py` passes for each unit; the audit shows a fitting clip for all six.
- [ ] Pictures of the run of each, looked at: gear, feet, no broken limbs.

## Implementer report

## Review
