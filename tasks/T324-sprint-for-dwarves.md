---
id: T324
title: The other Dwarves run with the Sprint clip, and the art rule follows the WBC2 speeds
status: review
implementer: claude
reviewer: codex
branch: claude/T324-sprint-for-dwarves
depends_on: [T248]
area: [art, hub]
scope: [art/models/dwarves/**, art/pipeline/**, content/art/unit-standard.json, content/art/unreal-units.json, hub/**, unreal/units/**, unreal/scripts/ue/**, unreal/NOTES.md, content/mechanics-map/control.json]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: look at the five animation/sprint clips in the Hub and at the units running in a match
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

- [x] A Hub test failed before the change and passes after it.
- [x] `verify.py` passes for each unit; the audit shows a fitting clip for all six.
- [x] Pictures of the run of each, looked at: gear, feet, no broken limbs.

## Implementer report

- The rule: `movement` in `content/art/unit-standard.json` keeps the cell (200 cm)
  and the limits; the speeds come only from `content/mechanics/move-speed.json`,
  in the Hub (`hub/server/unit-standard.js`), in the clip checks and in the Unreal
  importer (both through `art/pipeline/tools/pace.py`).
- Red, then green: Hub `unit-standard.test.js` 11 of 14 failed before the change;
  `every unit in the game is inside the standard` then failed for all six units
  ("speed 4 is 333 cm/s, the nearest clip (Jog) covers 208 and plays 1.6 times as
  fast") until the import and the audit. Now `node --test`: 298 passed, 0 failed.
- Sprint, own speed / speed of the match (Unreal measures the first): Infantry
  364/333, Crossbow 361/333, Smith 359/333, RuneLord 324/286, Lord 385/333 (Hero 465).
  All play at 0.87 to 1.21 times.
- The captured back bends 43 degrees and twists 54: quiver through the hat, shield and
  poleaxe behind the back. `Mocap` got `upright` and `calm` for that.
- `verify.py` passes on the blend and the FBX of the five, and on the clips of
  Runner, Berserker, Ballista, Peasant, Minotaur and Daemon. In a Sprint it lets a foot
  stand for 3 of 20 steps and a leg move 30 cm a frame (20 before; Infantry still 25).
- Units not in Unreal: all fit. Berserker is the closest to the edge, Jog at 1.25
  times (200 cm/s for Speed 2, 250). Peasant 1.04, Minotaur 0.99, Ballista 0.96, Daemon 0.85.
- The game holds two ways to move. The five now have Jog and Sprint there: nobody walks
  under 167 cm/s on level ground, so the Walk (80) would play at twice its speed.
  The Walk stays in the Hub and is imported, but not played.
- Unreal, in this worktree: the six units imported again, GPU instances and
  audit written by the scripts. `check_light_unit.py` for each of the five: 20 of
  20 drawn on the GPU, a click finds 20 of 20, run at 333 cm/s (RuneLord 286),
  `LOOK DONE`. `build_and_test.sh Warlords` after the import: tests passed, 141
  Success. Pictures of the run of each looked at (three frames): gear in the
  hands, legs whole, no broken limbs seen. Not verified: the films in motion,
  sliding feet by eye, a real match, a Hero at 465 cm/s (1.21 is computed only).
- Playwright `unit-standard.spec.js`: the changed test passes. `Home and the art pages
  warn...` and one test of `art-steps.spec.js` fail here also without this change:
  the page stays blank after a second navigation.
- Open: the owner's look at the clips. No independent reviewer and no critic ran.

## Review
