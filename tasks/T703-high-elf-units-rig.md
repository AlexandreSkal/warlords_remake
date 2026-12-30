---
id: T703
title: High Elves, skeleton and animations of the units
status: done
implementer: claude       # session the owner opened
reviewer: codex
branch: claude/T703-high-elf-units-rig
depends_on: [T694]
area: [art]
scope: [art/models/high-elves/**, art/models/humans/kit/**, art/pipeline/tools/**, content/art/high-elves/**, content/art/shared-parts.json]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Every unit of the High Elves has one joined model, a skeleton and its clips in the Hub, ready for Unreal (owner, 2026-12-30: "ta otimo pode seguir",
after he approved the light models of T694).

## Context

- Light models: `art/models/high-elves/units/README.md` (T694). Kit: `art/models/humans/kit/`, used with `KIT_UNITS=art/models/high-elves`.
- Longbow, Iceguard, Mystic and Dragon Knight are the base of the Wood and Dark Elves (`content/art/shared-parts.json`): their clips are shared.
- The owner on animation: WBC2 gives the deed, not the motion; captured motion, no foot slides, short steps.

## Requirements

1. Joined model at most 6,000 triangles, one mesh, one material, the shared humanoid skeleton for everyone on foot.
2. Clips: Walk and Run (one fits the balance speed), Idle, Attack, Death, and Convert for hero, Moonguard and Phoenix.
3. Published as `review`; only the owner approves.

## Acceptance checks

- [x] `kit/verify.py` (or the check of the kind of unit) passes for each unit, FBX included.
- [x] Pictures of every clip looked at.
- [x] `node hub/server/art-cli.js validate` has no problems.

## Result

All 13 units have `model/assembled`, `rig/body` and their clips in the Hub as `review`; the owner approves them there. Every check of the kits passes,
FBX included, and the pictures of the clips were looked at. No independent reviewer. The Wisps keep two materials on purpose. Not done here: the import in Unreal.
