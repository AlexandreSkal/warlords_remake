---
id: T649
title: A realistic death for the riders of the Humans
status: in-progress
implementer: claude
reviewer: codex
branch: claude/T649-rider-death
depends_on: [T607]
area: [art]
scope: [art/models/humans/**, content/art/humans/**, content/art/unreal-units.json, tasks/T649-rider-death.md, PROGRESS.md]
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

- [ ] `ride_verify.py` and `check_rig.py` pass for the three.
- [ ] New rig and clips in the Hub.
- [ ] In Unreal, seen in the match; `Warlords.Game` passes.

## Implementer report

## Review
