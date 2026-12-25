---
id: T310
title: Citadel high detail model with flush stones and the full keep roof
status: review
implementer: claude
reviewer: claude
branch: claude/T310-citadel-flush-stone
depends_on: [T300]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T310-citadel-flush-stone.md, tasks/T300-citadel-stone-walls.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body v004 (VA04) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button "new version of model/body", from v003): the
textures are bad, the roof of the central tower misses something, and the
bricks stick out and are too marked, unlike the concept.

## Acceptance checks

- [x] Stones lie flush with thin joints (`verify_high.py`: 4 cm from joint to face on the keep).
- [x] Keep roof as in the concept: gallery under it, beams over the eave, flat slate sides, arched drum windows.
- [x] No sky through the openings seen in the check pictures, also from a low angle.
- [x] New version of `model/body` in the Hub, in review, with an honest verdict.
- [ ] The owner approves.

## Implementer report

- `model/body` v004 (VA04), 1.4 million triangles, 76 MB, made by the scripts of T300.
- `verify_high.py` passes. Its wall check failed once at the foot of the keep: it measured to the middle of
  a long stone. It now uses the real width of each stone.
- Known differences: tower feet wider than in the picture (kept from v003, not in the note), roof sides a
  little more angular than in the four sides, stones more regular, iron darker.
- No independent reviewer ran.

Next, by the owner's button: mark `tripo` with `--author owner`, then the light model baked from v004.
