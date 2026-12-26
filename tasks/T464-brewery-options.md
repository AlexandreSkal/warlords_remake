---
id: T464
title: Three options of the Dwarf Brewery, Original (WBC2)
status: review
implementer: claude
reviewer: claude
branch: claude/T464-brewery-options
depends_on: [T233, T369, T420]
area: [art]
scope: [content/art/dwarves/brewery/**, art/concepts/dwarves/brewery/**, tasks/T464-brewery-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of VA01, VB01 and VC01 in the Hub, or ask for changes
---

## Goal

Owner request from the Hub Flow (2026-12-26): three versions of the WBC2 Brewery (BPBR) with the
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
| `option-a` | VA01 | Fiel: Colmeia de Barro e Telha Dourada | pass: all 22 parts |
| `option-b` | VB01 | Nosso estilo: Carvalho e Faixa Azul | pass: tower roof rounder than in WBC2 |
| `option-c` | VC01 | Moderna: Casa da Caldeira | soft_fail: hall 14 % too large in the game picture |

- Drawn by Codex, with two rounds of corrections each. It drew the building 20 to 35 % too large beside the dwarves;
  `fix_option.sh` now puts the picture, made smaller, on a green canvas at the place of the guide, and the tool fills the rest.
- The original has no iron dome here: hall and tower keep their golden shingles, as the Trading Post does.
- B changed: broken clay layers, larger shingles, oak and iron, oak barrels, iron rings for the knockers, and a blue band under
  the tower roof, because from behind the original shows almost no team colour.
- C changed: the ball is a steam kettle with a pipe, the ring a steam vent, a mug on the door, ramp, casks with taps, hoops on the rail.
- Recommended: A, with the blue band of the tower from B in the final concept.
- Plot: the round hall is 10.9 m deep on 5 cells (10 m), and barrels and rail stand before it, as in WBC2. In 10 m the door would
  be too low for a dwarf of 2.24 m. The door is 0.3 m higher than in the sprite. Check the ways of units in the game step.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
