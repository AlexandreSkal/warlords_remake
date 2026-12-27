---
id: T528
title: Titan (Dwarf), third light model with a natural hammer arm
status: review
implementer: claude
reviewer: claude
branch: claude/T528-titan-hammer-arm
depends_on: [T524]
area: [art]
scope: [content/art/dwarves/atdx/**, art/models/dwarves/atdx/light/**, tasks/T524-titan-light-retake.md, tasks/T528-titan-hammer-arm.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Accept the light model of the Titan (model/light VA03) in the Hub, and choose its size (the bearers at 1.40 m or the group at 5.6 m).
---

## Goal

Owner request from the Hub (2026-12-27), a new `model/light` from v002: "As correcoes ficaram boas mas agora o braco do
martelo esta meio torto consegue achar uma posicao mais natural para ele?". Nothing else changes.

## Acceptance checks

- [x] Elbow down at his side, wrist nearly in line, fist closed round the haft, as in `concept/character` VA02.
- [x] The hammer cuts neither the throne nor the helmet, and stays clear of chest and thigh on the high model.
- [x] At most 6,000 triangles; `verify.py` passes; `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts it.

## Implementer report

- Cause: `pose.py` gave the hand a direction of its own, so the elbow went up and the wrist bent. Now the hand follows the
  forearm, and `GRIP`, `HAFT` and `ELBOW` place it as in the concept.
- Only `body-light.glb` and the place of the hammer changed; the other seven pieces are the same files. The king was reduced
  and baked again, so his triangles lie a little differently everywhere.
- Not seen in Unreal.

## Review

Self-review by Claude, by eye against v002 and the concept, with `verify.py` and a mesh overlap check; no independent reviewer ran.
