---
id: T519
title: Three options of the Harpy
status: review
implementer: claude
reviewer: claude
branch: claude/T519-harpy-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/aaha/**, art/concepts/dwarves/aaha/**, art/pipeline/styles/dwarves.md, tasks/T519-harpy-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of VA01, VB01 or VC01 of the Harpy in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-27): three versions of the WBC2 Harpy (AAHA) with the
fixed roles of T233: Fiel, Nosso estilo and Moderna.

## Acceptance checks

- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Asas Castanhas e Garras Rubras | soft_fail: straps read as one V neckline; claws a brighter red; dark tufts missing in the battle |
| `option-b` | VB01 | Nosso estilo: Harpia da Montanha | soft_fail: tufts lost; upper back covered; straps a stronger blue; thick black shanks |
| `option-c` | VC01 | Moderna: Mulher e Ave | soft_fail: hair twice as wide as the original; cloth ends longer in the battle; straighter legs |

- Drawn by Codex on a scale guide of plain shapes (`scale/`), with one round of corrections (`fix_option.sh`).
  The straps of B came out electric blue and were calmed by `calm_blue.py`.
- Size, from the sprite in the scale of our Eagle: 1.55 m from hair to claws with bent legs, 2.6 m across.
- All three: the garment covers the chest at the sides, where the portrait looks bare.
- B changed: matted hair, scars, heavier build, broad feathers, thicker claws and shanks, tunic to the middle of
  the thighs with a belt; for the race style and to read from the game camera.
- C changed: feathers on shoulders, back and thighs, scaled forearms, owl tufts, garment of wrapped cloth with two
  trailing ends, dark band on the feathers; for real anatomy and more team colour from behind.
- Recommended: A, with the claws darker and a longer back of the garment, because the blue is small in flight.
- Open: in WBC2 and in `content/balance/units/harpy.json` the Harpy belongs to the Undead, Orcs, Dark Elves and
  Daemons, not to the Dwarves. Before Unreal the owner decides whether the Dwarves train it.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
