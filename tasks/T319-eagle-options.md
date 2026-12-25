---
id: T319
title: Three options of the Eagle
status: review
implementer: claude
reviewer: claude
branch: claude/T319-eagle-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/aaeg/**, art/concepts/dwarves/aaeg/**, tasks/T319-eagle-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three concepts of the Eagle in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Eagle
(AAEG) with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Cabeça Branca e Cauda Azul | pass: all 16 parts |
| `option-b` | VB01 | Nosso estilo: Couro e Ferro | soft_fail: some wing-tip feathers without white in one view; the blue cloth is hardly seen in the battle |
| `option-c` | VC01 | Moderna: Faixas nas Asas | pass; claw blades seen only from the front |

- Recommended: A. Humans, Dwarves and Barbarians share this unit
  (`content/balance/units/eagle.json`), and A carries nothing of one race. Its blue is
  only the tail; the wing stripes of C could be added to it, in the texture alone.
- Size: span 2.6 m, as on the sprite beside a dwarf (1.40 m). Shown 2 m above the ground (our choice).
- B and C were corrected once (`fix_option.sh`), the battle of B once more on an
  enlarged part (`fix_cloth.sh`); its cloth is still not right.
- Later: the bird needs its own skeleton (wings, tail, feet); the shared one is humanoid.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
