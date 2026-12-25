---
id: T341
title: Final concept of the Crystal Mine
status: review
implementer: claude
reviewer: claude
branch: claude/T341-crystal-mine-concept
depends_on: [T336]
area: [art]
scope: [content/art/common/crystal-mine/**, art/concepts/common/crystal-mine/**, tasks/T336-crystal-mine-options.md, tasks/T341-crystal-mine-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve or comment the final concept of the Crystal Mine (VA02) in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): the owner picked option A, Fiel (VA01).
Refine it into `concept/character`, the finished mine, with its size in the scale guide and
no detail lost.

## Acceptance checks

- [x] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] The parts of VA01 and of `wbc2-details.md` checked one by one.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- Codex was at its image limit (429, back on 2026-12-25 at 19:05) and so was Antigravity (until
  2026-12-31). So the mine was modelled in Blender on the measures of `scale/blockout.py`
  and rendered: `character.py`, run by `draw_character.sh`. The dwarves are the approved Dwarf Infantry.
- Corrected from VA01: small pits instead of scales, an uneven foot with a light kite face
  instead of a regular cone, rubble of wedged broken rocks instead of round boulders.
- Kept from VA01: outline, rune and two dots, three crystals with buds, cart with blue rim,
  plank wheels with iron, two kegs without hoops, loose rocks, places and colours.
- Different from VA01: the look is that of a render, a little plainer than a drawn picture; the
  kegs stand a little further forward; small chips of rock lie on the ground.
- `character-prompt.txt` is ready to draw the same concept with Codex, if the owner prefers that.
- For the next stages: the four sides, the ruin and the half restored mine can come from this
  same solid (`character.py -- build`), so they cannot differ from the concept. As with the Ballista
  (T311), it can also be the base of the high detail model.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
