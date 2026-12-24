---
id: T193
title: Dwarven Smith T-pose, hammer, cap, tongs and views
status: review
implementer: claude
reviewer: claude
branch: claude/T193-dwarven-smith-gear
depends_on: [T187, T190]
area: [art]
scope: [content/art/dwarves/dwarven-smith/**, tasks/T193-dwarven-smith-gear.md, tasks/T187-dwarven-smith-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at the body and pieces of the Dwarven Smith in the Hub and go on to the 3D model, or ask for changes
---

## Goal

The owner approved the concept VA02 (2026-12-24) and asked for the T-pose and
the hammer. This is the Views stage of the Flow: steps `gear` and `views`.

## Acceptance checks

- [x] `concept/body`, `hammer`, `cap` and `tongs`, 2048 px, strict front.
- [x] Four sides of each in `views/`, with one height per item.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner accepts them; then mark `gear` and `views`.

## Implementer report

- The hammer is the short one the owner asked for in T190 (option-a VA03). Both
  hands use the same model.
- The cap is a separate piece, as the standard asks for headgear; the body has
  short hair that fits under it.
- Mirrored: right side of the body and the cap, back and right of hammer and tongs.
- Known: the shirt is greyer at the side and back, a faint fine texture is left
  on the side of the apron, and the side view hints at laces on the boots.
  Follow the front at the bake.
- The game picture of the concept (VA02) still shows one hammer; the one of
  option-a VA03 shows two.

## Review

Self-review by Claude; no independent reviewer ran.
