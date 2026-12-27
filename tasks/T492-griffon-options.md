---
id: T492
title: Three options of the Griffon
status: review
implementer: claude
reviewer: claude
branch: claude/T492-griffon-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/aari/**, art/concepts/dwarves/aari/**, art/pipeline/styles/dwarves.md, tasks/T492-griffon-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: pick one of the three options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Griffon (AARI)
with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Juba Azul e Asas Creme | soft_fail: no hook on the dark wing line in the rear view; feather rows of the front half clearer than in WBC2 |
| `option-b` | VB01 | Nosso estilo: Fera da Montanha e Latão | pass; the mane came out as broad feathers, not matted hair |
| `option-c` | VC01 | Moderna: Caçador de Penas Azuis | pass; the leather of the cuffs is hardly seen |

- Drawn by Codex. A needed two rounds: its first wings were flat furry boards. The second round (`fix_option.sh`)
  borrowed the build of the wings of C, with the pattern of WBC2; the first round is not kept.
- The sheets have a fourth view, the strict side: from the front a lion body is not seen.
- Size: span 3.55 m, 2 m from beak to rump, in the WBC2 scale against our Eagle (156 to 114 pixels; 2.6 m).
- B changed: heavier body, matted grey-brown fur, larger scales on the shoulders, broader dark brown bars, larger
  tuft and claws, a brass ring under each ankle band.
- C changed: mane of long feathers, eye stripe, line on the spine, seven wing fingers, cuffs, feather spade on the tail.
- Recommended: A. Dwarves, Minotaurs and Wood Elves share this unit (`content/balance/units/griffon.json`) and
  A carries nothing of one race; its blue mane already reads from the game camera.
- Later: needs its own skeleton, a quadruped with wings.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
