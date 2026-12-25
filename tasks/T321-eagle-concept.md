---
id: T321
title: Eagle final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T321-eagle-concept
depends_on: [T319]
area: [art]
scope: [content/art/dwarves/aaeg/**, art/concepts/dwarves/aaeg/**, tasks/T321-eagle-concept.md, tasks/T319-eagle-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the final concept of the Eagle (VA02) in the Hub, or ask for a change
---

## Goal

The owner picked option A, Fiel: Cabeça Branca e Cauda Azul (VA01, Hub button,
2026-12-25): refine it into `concept/character`, strict front in full detail,
with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 16 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- Three pictures: the front, the battle, and `sheet.png` with the bird from straight
  above and below, because a strict front hides the tail (the team colour) and the
  upper side of the wings, which is what the game camera sees.
- Codex ImageGen, run by `draw_character.sh`; `finish_character.py` makes the 2048 px
  and the pure white background. The drawings were 1672 and 1254 px wide.
- Corrected once each: six feathers at the wing tips of the sheet, now five; orange and
  white on the front edge of the gliding eagle's wings in the battle (`fix_battle_wing.sh`).
- Small differences left: the legs are a little longer than on the WBC2 sprite, as in
  VA01; the body is browner in the front than in the sheet (the sheet rules).
- For the next steps: no gear, so step `gear` is only the body. The wings are thin in
  the front, so the views need above and below, and the skeleton is its own.

## Review

Self-review by Claude, part by part against `wbc2-details.md`, with enlarged parts
of each picture; no independent reviewer ran.
