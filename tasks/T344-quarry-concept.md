---
id: T344
title: Final concept of the Quarry
status: review
implementer: claude
reviewer: claude
branch: claude/T344-quarry-concept
depends_on: [T334]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T334-quarry-options.md, tasks/T344-quarry-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the final concept of the Quarry (VA02) in the Hub.
---

## Goal

The owner picked option A, Fiel (VA01), and asked to go on (2026-12-25): refine it into
`concept/character`, the finished building.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] Every part of VA01 and of `wbc2-details.md` is there, at the size of the scale guide.
- [x] The faults of VA01 are gone: boulders like turnips, hill like thatch, skirt of equal
      round stones, lumps instead of slabs in the cart, few loose slabs at the mouth.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- 2026-12-25 01:45, blocked: Codex and `agy` answered 429. 09:04, the owner asked again: Codex
  still refuses until 19:05, Antigravity until 2026-12-31. So, as with the Ore and Crystal
  Mines, the quarry was modelled in Blender on the measures of `scale/blockout.py` and
  rendered: `character.py`, run by `render_character.sh`. Wood, cart, barrels, meadow and
  dwarves come from the script of the Crystal Mine, so the mines are one family.
- Corrected from VA01: broken rock instead of thatch; natural boulders with a slab lying
  against each instead of turnips with a horn; skirt of angular blocks of different sizes;
  slabs in the cart; loose blocks and two upright slabs at the mouth; foot ends in broken stone.
- Kept from VA01: outline, places, sizes and colours of the 20 parts, blue only on the rim
  of the cart and the panel of the sign.
- Different from VA01: the look is that of a render; the cart is the one of the Crystal Mine
  (boards 7 cm thick), with iron under the rim and a light ledge as in WBC2.
- `character-prompt.txt` and `draw_character.sh` draw the same concept with Codex, if the
  owner prefers a drawn picture.
- For the next stages: the four sides, the ruin and the half restored quarry can come from
  this same solid (`character.py -- build`), and it can be the high detail model.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
