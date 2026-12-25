---
id: T336
title: Three options of the Crystal Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T336-crystal-mine-options
depends_on: [T231, T233]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T336-crystal-mine-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the three options of the Crystal Mine in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Crystal Mine
(BRC0, level 1) with the fixed roles of T233: Fiel, Nosso estilo and Moderna. Second of the
four mines to be drawn, one family with the Gold Mine.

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
| `option-a` | VA01 | Fiel: Pedra da Runa | soft_fail: all parts there; scales instead of pits, foot too regular, rubble as separate boulders |
| `option-b` | VB01 | Nosso estilo: Granito e Carvalho | soft_fail: rune raised on the sheet (carved in the battle), some square blocks, tongue of the cart at the wrong end in the back view |
| `option-c` | VC01 | Moderna: Ardósia Partida | soft_fail: load like a pile of logs, orange lines on the rock edges, the same tongue, dwarves without axes |

- Image limit: Codex refused the corrections (429, back on 2026-12-25 at 19:05). Antigravity was
  not tried: its limit runs until 2026-12-31. To finish: `make_original.py`, then
  `fix_option.sh <a|b|c>`, and add the result as v002. Only the colour of the crystals of A was
  corrected, by `recolour.py`.
- Recommended: C. Its dark slate with the crystal crack says "crystal" from above, cannot be
  taken for the Quarry, and its cart and barrels are those of the Gold Mine the owner chose.
- B changed: weathered granite with lichen, larger carved rune, angular rubble with earth,
  thicker six-sided crystals, iron rim, corners and hoops.
- C changed: slate monolith, crack lined with crystals, foot of split splinters, slabs pushed up
  out of the ground, clearer crystals, cart and barrels of the Gold Mine.
- `common` still has no `style.json`. B and C follow the chosen Gold Mine (VC01) for wood and
  iron; proposed for this mine: dark natural rock, violet crystals, team colour on rune and rim.
- Size: 9.4 m high, 8 x 9 m on the ground, inside the 5 cells (10 m) of a mine. It is 2.2 m
  higher than the Gold Mine, as in WBC2.
- Our team blue is close to the crystals of WBC2; in B and C they are more violet for that.
- Levels 2 and 3 of WBC2 add a rune, a crystal group and a cart each: the plain stone above the
  rune and the free ground beside the cart are the room to grow.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
