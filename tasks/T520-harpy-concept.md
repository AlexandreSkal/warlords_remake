---
id: T520
title: Final concept of the Harpy from option A
status: review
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
owner_action: Approve VA02 of the Harpy in the Hub, or ask for a new version.
---

## Goal

The owner picked option A, Fiel: Asas Castanhas e Garras Rubras (VA01, Hub button, 2026-12-27):
refine it into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 20 parts of `wbc2-details.md` are there, over the front and the sheet of VA01 (underside of the wings: a guess, not drawn); no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## Implementer report

- The Codex limit (until 19:49 of 2026-12-27) still held when the owner pressed the button again, so VA02 (soft_fail) was
  composed from the one front already drawn. How: `art/concepts/dwarves/aaha/character.md`.
- Put right against VA01: wing span 1.63 heights (it had 1.1, the original has 1.7), four claws and a thumb on each hand,
  claws dark crimson, harpies of the battle at 0.79 of their size (0.15 of the picture, as in the scale guide).
- Left: the feathers are more regular than in a drawing, and the strap edges and the crossed panels are faint.
- No sheet of side and back: those of VA01 hold, but with wings too narrow. The views must use the span of VA02.
- For the next steps: no gear. Wings apart from the body, as the Eagle and the Firebat; bird legs, so its own skeleton.
- Open since T519: in WBC2 and in our balance it does not belong to the Dwarves.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
