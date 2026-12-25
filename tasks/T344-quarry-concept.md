---
id: T344
title: Final concept of the Quarry
status: blocked
implementer: claude
reviewer: claude
branch: claude/T344-quarry-concept
depends_on: [T334]
area: [art]
scope: [content/art/common/quarry/**, art/concepts/common/quarry/**, tasks/T334-quarry-options.md, tasks/T344-quarry-concept.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Ask for the concept of the Quarry again after 2026-12-25 19:05, when the image limit of Codex ends.
---

## Goal

The owner picked option A, Fiel (VA01), and asked to go on (2026-12-25): refine it into
`concept/character`, the finished building.

## Acceptance checks

- [ ] `concept/character` has `sheet.png` and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [ ] Every part of VA01 and of `wbc2-details.md` is there, at the size of the scale guide.
- [ ] The faults of VA01 are gone: boulders like turnips, hill like thatch, skirt of equal
      round stones, lumps instead of slabs in the cart, few loose slabs at the mouth.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

Blocked: no picture was made, nothing is in the Hub to review.

- 2026-12-25 01:45: Codex answered 429, `usage_limit_reached`, back at 19:05. `agy`
  answered 429, quota back in 153 h (2026-12-31).
- Ready: `character-prompt.txt` lists the 20 parts and folds in the corrections of
  `option-a-fix.txt`, so that one does not have to run by itself. `draw_character.sh` gives
  it to Codex with VA01, the scale guide, the original and the infantry; it ran up to the
  refusal of the image tool.

Next, on this branch:

1. `python3 art/concepts/common/quarry/make_original.py <primary checkout> <folder>/orig`
2. `art/concepts/common/quarry/draw_character.sh <folder>/c1 <folder>/orig`. Use a folder on
   disk: `/tmp` (16 GB, in memory) was full on 2026-12-25 and cut the copies short.
3. Check part by part, correct once if needed, `art-cli.js add common quarry concept character`
   with `--from concept/option-a@v001` and a title, validate, merge as review.
