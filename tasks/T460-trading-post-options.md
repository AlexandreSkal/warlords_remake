---
id: T460
title: Three options of the Dwarf Trading Post, Original (WBC2)
status: review
implementer: claude
reviewer: claude
branch: claude/T460-trading-post-options
depends_on: [T233, T369, T420]
area: [art]
scope: [content/art/dwarves/trading-post/**, art/concepts/dwarves/trading-post/**, tasks/T460-trading-post-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of VA01, VB01 and VC01 in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Trading Post (BPTP) with the
fixed roles of T233, in the building style `wbc2`. Level 1 only: it has no other level.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Casa em L e Porta de Presas | pass: all 24 parts |
| `option-b` | VB01 | Nosso estilo: Cumeeira de Ferro Azul | soft_fail: seven jars in the game picture, yard pillars and gable beam ends missing, clay too yellow |
| `option-c` | VC01 | Moderna: Casa de Câmbio | soft_fail: 8 % too small in the game picture, thin slabs, one too many |

- Drawn by Codex; one round of corrections for A, two for B and C (`fix_option.sh`).
- The original has no iron dome: roofs and turret are wooden shingles, so they stay shingles in all three. Clay,
  bare iron and blue paint tie it to the base.
- B changed: riveted blue iron ridge twice as wide, layered ochre clay, clay rim under the turret, deep grooves on the
  pillars, real casks, ore in the cart, iron ring for the skull. For the family and for the game camera.
- C changed: the turret is a barred counting house, tusks stand free in iron shoes, scale plate on the door, shop window,
  hoists, market table. It says "trade" more clearly.
- Recommended: A, with the wider blue ridge of B in the final concept, because the stripe of A is thin from above.
- Dwarves are 2.24 m in the guide (rule of T420), the first building of this base drawn so; in the older pictures
  they look smaller beside the buildings.
- Plot: 17.6 x 16.6 m against 9 x 8 cells (18 x 16 m). The wares fill the yard, which the footprint counts as occupied:
  check the ways of units in the game step.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
