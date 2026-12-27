---
id: T517
title: Final concept of the Firebat from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T517-firebat-concept
depends_on: [T516]
area: [art]
scope: [content/art/dwarves/aafb/**, art/concepts/dwarves/aafb/**, art/pipeline/styles/dwarves.md, tasks/T517-firebat-concept.md, tasks/T516-firebat-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve VA02 (concept/character) of the Firebat in the Hub, or ask for changes.
---

## Goal

The owner picked option A, Fiel: Vermelho Vivo e Listras Negras (VA01, Hub button, 2026-12-27):
refine it into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## Implementer report

- Three pictures, VA02: strict front, battle, and `sheet.png` from above and from the side at one scale,
  because the front hides the egg body, the stripes and most of the wings. How: `art/concepts/dwarves/aafb/character.md`.
- Put right against VA01: in the battle the wrist claws are red, the eyes do not glow, the dark ruff and the orange
  are gone, and the bats are 0.78 of their size there (they were too large beside the dwarves).
- The blue stripe is 0.04 of the span wide (sprite 0.025), to read from the game camera, as proposed in T516.
- Left: ears longer than on the sprite, as in VA01, and shorter from the side than from the front; the views decide.
  The underside of the wings is not drawn (a guess in the list).
- For the next steps: no gear, no legs. It needs its own skeleton, as the other flying animals.
- Open since T516: in WBC2 and in our balance it belongs to the Dark Dwarves and the Daemons.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
