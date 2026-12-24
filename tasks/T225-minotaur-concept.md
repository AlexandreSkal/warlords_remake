---
id: T225
title: Minotaur final concept from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T225-minotaur-concept
depends_on: [T224]
area: [art]
scope: [content/art/minotaurs/minotaur/**, art/concepts/minotaurs/minotaur/**, tasks/T225-minotaur-concept.md, tasks/T224-minotaur-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Approve concept/character (VA02) in the Hub, or ask for changes
---

## Goal

The owner picked option A, Corrente e Lã (VA01, Hub button, 2026-12-24): refine
it into `concept/character`, strict front in full detail, with its in-game
picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front,
      empty hands) and `in-game.png`, linked with
      `--from concept/option-a@v001`.
- [x] Every Minotaur in the battle holds the flail (VA01 shows a club on one).
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approves `concept/character`; then mark step `concept` and write
      `content/art/minotaurs/style.json` from it (look proposed in T224).

## Implementer report

Third run, 2026-12-24 19:40, after two runs refused by the image limit: drawn
with Codex ImageGen, one drawing each, in the Hub as VA02.

- Front: every part of option A kept. Less muscle, no orange cracks, empty
  hands. Drawn at 1254 px, white cleaned, enlarged to 1810 px tall on 2048.
- One small difference: the rope goes round the wrist only, not the fist.
- Game picture: all four hold the flail (VA01 had a club). They have rope on
  both wrists and a more muscular chest than the front; the front rules.
- No `wbc2-details.md` exists for this unit (options made before T233): checked
  against option A and the WBC2 sheet. Open vest with a light edge, belt with a
  big buckle, short breeches, up-curved horns, mane and flail are there. Hooves
  instead of human feet, as in option A.
- Prompts used: `art/concepts/minotaurs/minotaur/character-*-prompt.txt`.
- The flail is its own piece in step `gear`.
- After the owner approves: mark step `concept`, write
  `content/art/minotaurs/style.json` (proposal in T224).

## Review

Self-review by Claude; no independent reviewer ran.
