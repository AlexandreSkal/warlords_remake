---
id: T294
title: Three options of the Dwarf Tower
status: done
implementer: claude
reviewer: claude
branch: claude/T294-tower-dwarf-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/tower-dwarf/**, art/concepts/dwarves/tower-dwarf/**, tasks/T294-tower-dwarf-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request from the Hub Flow (2026-12-24): three versions of the WBC2 Dwarven
Tower (BWTD) with the fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera, given to every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Barro e Cobre | all 13 parts kept |
| `option-b` | VB01 | Nosso estilo: Granito e Ferro | all there; sheet corrected once (brackets too sparse) |
| `option-c` | VC01 | Moderna: Elmo de Guerra | all there; round wall instead of 16 faces, foot a little wide |

- Recommended: B. It belongs with the approved Citadel (VA06) and keeps every
  identifying detail; the copper windows and pale caps read well from above.
- The tower has no levels in WBC2, so only one is drawn.
- Our size: 11.5 m high, foot 4.2 m, widest ring 4.9 m, inside 3 x 3 cells.

### Open points for the owner

- WBC2 shows no door, yet the tower holds 4 units. Only C has one.
- For the final concept of B: number of brackets (sheet 20, game picture fewer).

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no
independent reviewer ran.

Owner, 2026-12-25: not accepted; new versions of the three options in T339.
