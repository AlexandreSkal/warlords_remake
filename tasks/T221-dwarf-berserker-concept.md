---
id: T221
title: Dwarf Berserker final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T221-dwarf-berserker-concept
depends_on: [T220]
area: [art]
scope: [content/art/dwarves/dwarf-berserker/**, tasks/T221-dwarf-berserker-concept.md, tasks/T220-dwarf-berserker-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Look at concept/character v002 (VA02) of the Dwarf Berserker in the Hub; approve it or ask for a new version
---

## Goal

The owner picked option A, Espinho de Ferro (Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` v002 (VA02) has `character-front.png` (2048 px,
      strict front, empty fists) and `in-game.png`, linked to
      `concept/option-a@v001`.
- [x] Same body height in the picture as the Dwarf Lord; the spike rises above.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character` v002; then mark step `concept`.

## Implementer report

- Changed from option A: smaller helmet of riveted plates, thicker spikes, dull
  dark iron without the cracked pattern, greaves with straps apart from the
  boots, plain faded blue wool.
- The blades stay in the front picture: they are strapped to the forearms, not
  held. The hands are empty fists.
- Three drawings of the front: the first was too smooth with blunt spikes, the
  second had a scaly pattern, the third is the one used.
- In the game picture the iron is a little lighter than in the front, and the
  blade lengths differ a little between the three Berserkers. The front rules.
- In step `gear` the helmet and one forearm blade (mirrored for the other arm)
  come off the body. The helmet hides the whole head, so the T-pose needs a
  drawn head, or the closed helmet stays on the body: decide there. The back of
  the tabard is in `concept/option-a` v001 `sheet.png`.

## Review

Self-review by Claude; no independent reviewer ran.
