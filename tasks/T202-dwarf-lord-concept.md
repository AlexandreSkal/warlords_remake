---
id: T202
title: Dwarf Lord final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T202-dwarf-lord-concept
depends_on: [T199]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, tasks/T202-dwarf-lord-concept.md, tasks/T199-dwarf-lord-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Approve concept/character v002 (VA02) of the Dwarf Lord in the Hub, or ask for a new version
---

## Goal

The owner picked option A, Senhor da Crista (Hub button, 2026-12-24): refine it
into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` v002 (VA02) has `character-front.png` (2048 px,
      strict front, empty hands) and `in-game.png`, linked to
      `concept/option-a@v001`.
- [x] Same body height in the picture as the approved Infantry; the crest
      rises above it.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character` v002; then mark step `concept`.

## Implementer report

- Changed from option A: dull dark iron without the crackle, real ring mail,
  greaves apart from the boots, slimmer trunk.
- Three drawings of the front: the first was narrower than the Infantry, the
  second too wide and squat with big hands, the third is between them.
- Hands are empty: the poleaxe is its own piece in the next step; its design is
  in `concept/option-a` v001 `sheet.png`.
- In step `gear` the helm with crest and mane, and the poleaxe, come off the
  body. The helm hides the hair and ears, so the T-pose needs a drawn head. The
  shoulder plates stay on the body: check that they let the arms lift in the
  two-handed swing.
- Left as is: one skeleton in the game picture has no sword.

## Review

Self-review by Claude; no independent reviewer ran.
