---
id: T520
title: Final concept of the Harpy from option A
status: blocked
implementer: claude
reviewer: claude
branch: claude/T520-harpy-concept
depends_on: [T519]
area: [art]
scope: [content/art/dwarves/aaha/**, art/concepts/dwarves/aaha/**, art/pipeline/styles/dwarves.md, tasks/T520-harpy-concept.md, tasks/T519-harpy-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: After 19:50 (Brasília) on 2026-12-27, answer "continua" in the chat of the Harpy; the image limit is back then.
---

## Goal

The owner picked option A, Fiel: Asas Castanhas e Garras Rubras (VA01, Hub button, 2026-12-27):
refine it into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [ ] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [ ] All 20 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## State (2026-12-27): stopped by the image limits, nothing in the Hub yet

Codex ImageGen refuses until 19:49 Brasília of 2026-12-27, `agy` for four days. One picture was drawn before that.

Done, in `art/concepts/dwarves/aaha/`:
- `character-wip/front-1.png`: first strict front, from `character-front-prompt.txt` + the parts now also in
  `character-common.txt`. Face, hair, tufts, straps and claws are right.
- `character-wip/front-guide.png`: the same with the right span and even legs (`set_proportions.py`). Only a guide.
- Prompts of the front fix and of the empty battlefield (`character-plate-prompt.txt`), not run with success yet.

Found, to put right against VA01:
- Its wings are 1.12 of the height across; the portrait and the scale guide have 1.7.
- In its battle the harpies are too large beside the dwarves (0.19 of the width; the guide has 0.15).
- `front-1.png` shows three claws on each hand, the list has four and a thumb; the cloth looks like denim.

Next, with `../aari/draw_character.sh`:
1. `character-front-fix-prompt.txt`, landscape 16:9, references `front-guide.png`, `front-1.png`, `original.png`.
   At the same time the plate, landscape 16:9, reference VA01 `in-game.png`.
2. From the final front: side and back at eye level, in parallel, joined at one scale as `sheet.png`.
3. Both harpies back on the plate at the right size, redrawn enlarged, as `../aafb/place_bats.py` did.
4. Check the 20 parts, add to the Hub as review with `--from concept/option-a@v001`, merge.
