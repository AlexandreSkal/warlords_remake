---
id: T481
title: Three options of the Dwarf College, Original (WBC2)
status: review
implementer: claude
reviewer: claude
branch: claude/T481-college-options
depends_on: [T233, T369, T420]
area: [art]
scope: [content/art/dwarves/college/**, art/concepts/dwarves/college/**, tasks/T481-college-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: pick one of the three options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 College (BPCL) with the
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
| `option-a` | VA01 | Fiel: Torre de Barro e Estrelas | pass: all 19 parts |
| `option-b` | VB01 | Nosso estilo: Suportes de Carvalho e Faixa Azul | pass: all 19 parts |
| `option-c` | VC01 | Moderna: Cúpula das Estrelas | soft_fail: clay looks a little like flat stones in the game picture; three steps, two on the sheet |

- Drawn by Codex. B had two rounds of corrections and a patch from round 2 (`patch_option_b.py`), C one round; the game
  pictures are painted over a collage at the size of the guide.
- B changed: broken clay layers, thick rims, oak brackets, larger stars, iron on the door, and a blue band at the waist, because
  from behind the original shows almost no team colour.
- C changed: riveted star dome with a brass shutter, curved ribs, stars on an iron arch, steps, square posts, tall buttresses.
- Recommended: A, with the blue waist band of B in the final concept.
- Size: 14.2 m high, 8.9 m in the match: taller than the other buildings of the base. It may hide units behind it; check in the game step.
- The two rails and the sill reach 3.65 m from the middle, inside the 4 x 4 cells but near the cut corners of its plot.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
