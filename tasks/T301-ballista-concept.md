---
id: T301
title: Dwarf Ballista final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T301-ballista-concept
depends_on: [T299]
area: [art]
scope: [content/art/dwarves/ballista/**, art/concepts/dwarves/ballista/**, tasks/T301-ballista-concept.md, tasks/T299-ballista-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Approve the final concept of the Ballista in the Hub, or ask for changes
---

## Goal

The owner picked option A, Fiel: Madeira Vermelha e Aço (VA01, Hub button,
2026-12-24): refine it into `concept/character`, strict front in full detail,
with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 19 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## Implementer report

- Front: Codex's image tool refused it twice as "violence", with two different
  prompts, so it was not drawn. It is modelled part by part in Blender
  (`art/concepts/dwarves/ballista/build_front.py`) from the list, the places of
  `scale/blockout.py` and the look of VA01. Textures: Poly Haven, CC0, in
  `~/.cache/warlords-T301/textures` (names in the script).
- `sheet.png` in the same version shows the same model from the two corners,
  because the front hides the beams, floor, wheel faces and most of the lock.
- In-game: Codex ImageGen, one drawing. The six dwarves are on watch and there are
  no skeletons: the first prompt, with the fight, was refused too.
- Changed from VA01 on purpose: the peg now sits over the front wheel, as in WBC2
  (it was inside the wheel in the scale guide, corrected); the wide strap is wide;
  rivets on the straps; rust in broad stains, no speckled pattern; string as a
  twisted cord; the roller shows behind the front wall.
- In the in-game picture the near crank is a straight rod and the front half of the
  shaft is greyer. The front and the sheet rule.
- For the next steps: the script is a real model with separate parts, so the views
  can be rendered from it (`front`, `corner`, `rear`; add the sides) instead of
  drawn, and the parts that move (bow, bolt, roller, wheels) are already apart.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent
reviewer ran.
