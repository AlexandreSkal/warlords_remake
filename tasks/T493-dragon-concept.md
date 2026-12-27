---
id: T493
title: Dragon final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T493-dragon-concept
depends_on: [T491]
area: [art]
scope: [content/art/dwarves/aadr/**, art/concepts/dwarves/aadr/**, art/pipeline/styles/dwarves.md, tasks/T493-dragon-concept.md, tasks/T491-dragon-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve the final concept (VA02) in the Hub, or ask for a change
---

## Goal

The owner picked option A, Fiel: Vermelho com Pontas Azuis (VA01, Hub button,
2026-12-26): refine it into `concept/character`, strict front in full detail,
with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept`.

## Implementer report

- Three pictures: the front, the battle, and `sheet.png` with the dragon from above and
  from the side at one scale, because a strict front hides wings, neck and tail.
- Codex ImageGen, run by `../aaeg/draw_character.sh`; `../aaeg/finish_character.py` makes the
  2048 px and the white background, `make_sheet.py` joins the two views.
- Better than VA01: slim lyre horns, thinner neck in the battle, all four blue finger ends of
  each wing also in the front (the innermost was missing), real hide instead of plastic.
- Corrected on the way: extra cheek spikes (front, and side with `fix_side_spike.py`), wings
  drawn backwards from above, and the hook of the wing away from the wrist in the side view.
- Small differences left: from above the neck is a little thicker than on the sprite; the blue
  has fine red lines seen close; the body looks heavier in the front than from the side
  (the sheet rules the proportions).
- For the next steps: no gear, so step `gear` is only the body. The wings are edge-on in
  the front: send body and wing apart, as for the Eagle (T345). It needs its own skeleton.

## Review

Self-review by Claude, part by part against `wbc2-details.md`, with enlarged parts
of the pictures; no independent reviewer ran.
