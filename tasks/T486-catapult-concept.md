---
id: T486
title: Final concept of the Catapult from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T486-catapult-concept
depends_on: [T484]
area: [art]
scope: [content/art/dwarves/asca/**, art/concepts/dwarves/asca/**, tasks/T486-catapult-concept.md, tasks/T484-catapult-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve concept/character in the Hub, or ask for changes
---

## Goal

The owner picked option A, Fiel: Madeira Quente e Funda Amarela (VA01, Hub button,
2026-12-26): refine it into `concept/character`, strict front in full detail, with its
in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 27 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## Implementer report

- Front and `sheet.png` (front and both corners) are renders of one Blender solid,
  `art/concepts/dwarves/asca/build_machine.py`: the places of `scale/blockout.py`, the
  look of VA01, so the views agree with each other. Method and textures of the Ballista (T301).
- The front hides the arm, wheel faces, half-moons and the ball: see them in `sheet.png`.
- Set right against VA01, by the list: the iron ring of the cross pin, a cord with two
  strands, iron rings on the roller, no net of cracks on the iron, all three rings seen.
- `in-game.png`: Codex edits the picture of VA01, only the machine is redrawn
  (`draw_battle.sh`, `character-battle-prompt.txt`).
- For the next steps: PARTS of the script are the parts that move (arm, weight, sling, ball,
  winch, wheel) and the body; `wheel:left`, `arm:front` and so on render each one alone.
- Open question: blue only on the two caps, as in WBC2, or also a blue winding on the arm (VB01).

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
