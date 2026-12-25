---
id: T416
title: Three options of the Dwarf Workshop in the Original (WBC2) style
status: review
implementer: claude
reviewer: claude
branch: claude/T416-workshop-options
depends_on: [T233, T362, T369, T373]
area: [art]
scope: [content/art/dwarves/workshop/**, art/concepts/dwarves/workshop/**, tasks/T416-workshop-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three Workshop options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Dwarf Workshop (BPWS) with
the fixed roles of T233, all in the building style `wbc2` (clay), so that it looks like one base
with the Armory, the Citadel and the Tower. Level 1 only: the Workshop has no other level.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a title that starts
      with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Duas Chaminés e Caveiras | soft_fail: 20 parts there; lower step too grey and clean |
| `option-b` | VB01 | Nosso estilo: Porta Azul e Virotes | soft_fail: on the sheet the two foot steps melt into one |
| `option-c` | VC01 | Moderna: Cúpula que Abre e Balcão | soft_fail: crossbows hardly read; building about 15 % too large |

- Drawn by Codex (its image quota is back), then A and B corrected once (`fix_option.sh`): the wall
  looked like wood, the foot of A was cut blocks, its ramp a hard staircase.
- Pose: turned as in the sprite, door to the right and window to the left of the camera. From the
  door side the window is hidden and one chimney stands behind the dome.
- Recommended: B. Same shape, clay and blue door as the approved Armory; the side reads best.
- B changed: blue door frame, higher bands, larger rivets, broken clay layers, ring knockers for the
  skulls, workbench inside, racks of thick bolts (it researches Fletcher and Bowyer).
- C changed: shells on an iron rail, chimneys in lengths with bent cowls and flues, shop counter with
  shutter, blue only on the inner door frame, cleats on the ramp, flared foot, crossbows in a rack.
- Style against role: in A the door frame stays pale stone, as in WBC2; blue is only on the bands.
- Size: drum 6.5 m, chimneys 9.1 m, meant for the 5 x 4 cells of the balance. The ramp points at a cut
  corner of that footprint: check it when the building enters the game.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
