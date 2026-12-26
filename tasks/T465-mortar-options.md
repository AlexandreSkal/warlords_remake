---
id: T465
title: Three options of the Dwarf Mortar, Original (WBC2)
status: review
implementer: claude
reviewer: claude
branch: claude/T465-mortar-options
depends_on: [T233, T369, T420]
area: [art]
scope: [content/art/dwarves/mortar/**, art/concepts/dwarves/mortar/**, tasks/T465-mortar-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Mortar in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Mortar (BWMO) with the fixed
roles of T233, in the building style `wbc2`. Level 1 only: it has no other level.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Title | Check against the list |
|---|---|---|
| `option-a` | Fiel: Ferro Liso e Madeira Clara | pass: all 19 parts; wood a little yellow |
| `option-b` | Nosso estilo: Fornalha de Barro | pass: all 19 parts, furnace of clay |
| `option-c` | Moderna: Cano Inclinado e Bombas | pass: every identifying detail; bombs, toothed arc and sleeper are new |

- Drawn by Codex; one round of corrections, then the game picture again from a collage with the right sizes.
- The original is a machine without any wall, so A has no clay: iron, copper and blue tie it to the base.
- Recommended: B. Its clay furnace makes it one of the base, and the dark oak and the wider blue read well from above.
- Size: 6.4 x 6.4 m on the ground, turned 45 degrees, against 4 x 3 cells (8 x 6 m): 0.2 m over at front and back.
- To decide in later stages: whether the barrel moves when it shoots. In WBC2 it never does.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
