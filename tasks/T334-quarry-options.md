---
id: T334
title: Three options of the Quarry
status: review
implementer: claude
reviewer: claude
branch: claude/T334-quarry-options
depends_on: [T231, T233, T328]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T334-quarry-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Quarry in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Quarry (BRS0,
level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. Second of the four
mines, same family as the Gold Mine (owner's choice there: VC01, Moderna).

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera, checked against the sprite.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner picks one option.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Colina Cortada | soft_fail: all parts there; boulders like turnips, skirt of equal round stones, lumps and not slabs in the cart |
| `option-b` | VB01 | Nosso estilo: Pedra Clara | soft_fail: all parts there; the cut looks like planks, boulders like animal heads |
| `option-c` | VC01 | Moderna: Degraus e Cunhas | pass; boulder on a narrow foot, lower one split in four, gap in the skirt |

- **Corrections not run.** After the first round Codex reached its daily image limit (back on
  2026-12-25, about 19:15) and `agy` answered 429 until 2026-12-31. `option-a-fix.txt`,
  `option-b-fix.txt` and `option-c-fix.txt` are ready:
  `fix_option.sh <a|b|c> <empty folder> <folder with sheet.png, in-game.png and the two originals>`;
  the pictures to correct are v001 of each slot. Add the result as v002.
- Recommended: C. It says "stone" at once from above, and shares cart, wood and iron with
  the Gold Mine the owner chose (VC01, also Moderna).
- B changed: grey rock with moss, pale cut, oak ladder tied with rope, iron on cart and
  barrels, iron wedges in the split boulder, stones at the foot of the sign, painted hide.
- C changed: the round cut is three steps, the scar a split slab with wedge holes, turf on
  the outer slope, a stack of squared slabs at the mouth, the cart of the Gold Mine, sign larger.
- `common` still has no `style.json`. The look proposed in T328 holds; for the quarry it adds
  cool grey rock with pale fresh faces and a little turf. Team colour: cart rim and sign.
- Size: 9.6 m wide, hill 3.2 m, inside the 5 cells (10 m) of a level 1 mine. The guide shows
  28 m of ground across the screen, as for the Gold Mine. Room to grow: WBC2 makes the hill
  higher and adds ladders, carts and signs; in C, more steps.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
