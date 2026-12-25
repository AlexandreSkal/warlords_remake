---
id: T315
title: Citadel high detail model with the stones and colours of the concept
status: review
implementer: claude
reviewer: claude
branch: claude/T315-citadel-concept-stone
depends_on: [T310]
area: [art]
scope: [art/models/dwarves/citadel/**, content/art/dwarves/citadel/**, PROGRESS.md, tasks/T315-citadel-concept-stone.md, tasks/T310-citadel-flush-stone.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at model/body v005 (VA05) in the Hub and approve or leave a note
---

## Goal

Owner (2026-12-24, Hub button "new version of model/body", from v004): bricks more in the style of the
concept, and the colours of the details closer to it.

## Acceptance checks

- [x] Stones laid as in the concept: irregular, worn corners, thin joints, big ones at the foot; still flush (3.9 cm).
- [x] Colours measured against the four sides, material by material (`look_colors.py`).
- [x] `verify_high.py` passes: stone from foot to top, outline 96 to 98 %.
- [x] New version of `model/body` in the Hub, in review.
- [ ] The owner approves.

## Implementer report

- `model/body` v005 (VA05), 1.7 million triangles, 94 MB, made by the scripts of T300 and T310.
- Middle colour, concept and model (sRGB): stone 96 90 72 / 100 94 79, iron 98 95 95 / 89 86 89, slate
  101 102 101 / 97 99 102, frames 100 90 73 / 96 90 74, mud 111 93 73 / 109 91 71. Straps 90 85 73 / 79 69 61
  and wood are thin, so the pixels round them count too.
- Banners, fire and the darker chimney follow `concept/character` v005; the four sides do not show the first two.
- Known differences: iron a little darker and less shiny than in the concept, feet of the towers wider (since
  v003), no crane, cart or smoke.
- No independent reviewer ran.

Next, by the owner's button: mark `tripo` with `--author owner`, then the light model baked from v005.
