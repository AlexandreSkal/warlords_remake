---
id: T649
title: A realistic death for the riders of the Humans
status: review
implementer: claude
reviewer: codex
branch: claude/T649-rider-death
depends_on: [T607]
area: [art]
scope: [art/models/humans/**, content/art/humans/**, content/art/unreal-units.json, unreal/NOTES.md, tasks/T649-rider-death.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner, 2026-12-29: the death of the knight must be more realistic; it does not have to follow WBC2. Then: refine it.
Done for the three riders that share the clip: Mercenary, Knight and Knight Lord.

## Context

In T607 the horse fell on its right side with the rider stiff in the saddle. The legs of the rider were skinned to the
horse, so he could not leave it. Limits stay as they are: 6000 triangles, 35 bones.

## Requirements

1. The horse falls as one that is hit at a gallop: forelegs, chest, side; it kicks, lifts its head and lies still.
2. The rider is thrown off, lands and rolls away; the sword leaves his hand.
3. Nothing in the ground, no jump of a joint, no stretched skin; the other clips keep their movement.

## Acceptance checks

- [x] `ride_verify.py` and `check_rig.py` pass for the three.
- [x] New rig and clips in the Hub.
- [x] In Unreal, seen in the match; `Warlords.Game` passes.

## Implementer report

- `kit/ride.py`: the legs of the rider are bones of his own; two bones that nobody sees move were merged, so it stays at 35.
- `kit/ride_clips.py`: the fall, with the horse and the rider brought to the ground each by itself; `KEYS` in a unit's
  `animation/keys.py` changes single values. The Mercenary ends on his face, as his long cloak cannot lie under him.
- `kit/ride_verify.py`: in the Death nothing of the two may be in the ground. The three pass, with `check_rig.py` and the exported files.
- Hub: `model/assembled`, `rig/body` and every clip v002 of the three, approved by the agent that made them (the rule of T607).
- Unreal: imported again from an empty folder (NOTES says why), audited, filmed in a match: `film_effects.sh <out> humans`.
- Tests in the primary checkout: Hub 398, `Warlords.Game` 227 of 228 pass. `Hud.Screen.Upgrade` did not run: it needs 22 GB and 17.6 were free.
- **Left to run:** `unreal/scripts/build_and_test.sh Warlords.Game.Hud.Screen.Upgrade`. Tried again four times on 2026-12-30 and it never started:
  twice no memory (5.5 GB could be taken the first time), once the scratch folder of its log was gone, once `with-ram.py` stopped
  while it waited (`FileNotFoundError` in `reserve`: the `.job` file of another session went away between the listing and the reading).
- No independent reviewer ran.

## Review
