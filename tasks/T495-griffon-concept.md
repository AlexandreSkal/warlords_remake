---
id: T495
title: Final concept of the Griffon from option A
status: review
implementer: claude
reviewer: claude
branch: claude/T495-griffon-concept
depends_on: [T492]
area: [art]
scope: [content/art/dwarves/aari/**, art/concepts/dwarves/aari/**, art/pipeline/styles/dwarves.md, tasks/T495-griffon-concept.md, tasks/T492-griffon-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: approve concept/character in the Hub, or ask for changes
---

## Goal

The owner picked option A, Fiel: Juba Azul e Asas Creme (VA01, Hub button, 2026-12-26):
refine it into `concept/character`, strict front in full detail, with its in-game picture.

## Acceptance checks

- [x] `concept/character` has `character-front.png` (2048 px, strict front, white) and
      `in-game.png`, linked with `--from concept/option-a@v001`.
- [x] All 22 parts of `wbc2-details.md` are there; no detail of VA01 is lost.
- [x] `node hub/server/art-cli.js validate` reports no problems.
- [ ] Owner approved `concept/character`; then mark step `concept`.

## Implementer report

- Three pictures, VA02: strict front, battle, and `sheet.png` from above and from the side at one
  scale, because the front hides the lion body, the blue tail and the upper side of the wings.
- Codex ImageGen (`draw_character.sh`), `finish_character.py` for 2048 px and pure white.
- Sizes were corrected with guides put together from the first drawings and redrawn clean: the body was a
  fifth too large in the front (`shrink_body.py`), too short from above and with too long a wing from the
  side (`set_proportions.py`). Now 0.43 of the span high and 0.56 long, beak to rump, in every view.
- Set right against VA01, by the list: the hook of the dark wing line, the smooth front half of the wing.
- Battle: both griffons redrawn enlarged (`fix_battle.sh`), pasted back by outline (`paste_battle.py`).
- Small differences left: enlarged, the wings in the battle look a little furry and the flying one shows
  a bit of brown before the blue of its tail. The front and the sheet rule.
- For the next steps: no gear; the ankle bands are cloth on the body. The underside of the wings is not
  drawn apart (a guess in the list: same pattern, darker). It needs its own skeleton, a winged quadruped.
- T493 and T494 were taken by other runs at the same moment, so this is T495.

## Review

Self-review by Claude, part by part against `wbc2-details.md`; no independent reviewer ran.
