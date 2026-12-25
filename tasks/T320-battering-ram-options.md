---
id: T320
title: Three options of the Battering Ram
status: review
implementer: claude
reviewer: claude
branch: claude/T320-battering-ram-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/asba/**, art/concepts/dwarves/asba/**, art/pipeline/styles/dwarves.md, tasks/T320-battering-ram-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Battering Ram in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Battering
Ram (ASBA) with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one; the final concept is the next stage.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Cabeça de Cobre | pass; the head reads a little more like an ox than a goat |
| `option-b` | VB01 | Nosso estilo: Carvalho e Bode | soft_fail: no plank joints on the wheels; in the battle the blue cloth is too long and the dwarves have the wrong shield |
| `option-c` | VC01 | Moderna: Bronze Forjado | pass; thin horns differ between views, chains instead of flat links, dwarves a little too large |

- Recommended: A. It is the cleanest picture and has the wood and iron of the
  Ballista the owner approved (option A too), so both siege machines are one family.
- A and B were corrected once (`option-a-fix.txt`, `option-b-fix.txt`).
- The old idea of `styles/dwarves.md`, an anvil head under a plank roof, is out: it
  loses the beast head and the open frame, which identify the original (T233).
- Our size: 4.4 x 1.95 x 1.8 m, wheel 0.68 m, in the WBC2 scale against the Ballista.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
