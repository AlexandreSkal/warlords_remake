---
id: T625
title: The upgrade pictures of the Barbarians, and one drawing for every race that shares it
status: review
implementer: claude
reviewer: owner
branch: claude/T625-barbarian-upgrade-pictures
depends_on: [T553, T623, T624]
area: [art, hub]
scope: [content/ui/upgrade-drawings/**, content/ui/pictures/**, art/concepts/barbarians/upgrades/**, hub/server/upgrades.js, hub/server/upgrade-cli.js, hub/server/upgrade-publish.js, hub/public/pages/upgrades.js, hub/test/upgrades.test.js, art/pipeline/README.md, AGENTS.md, tasks/T625-*, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /races/barbarians/tech-tree and say which pictures should be drawn again
---

## Goal

Owner, 2026-12-29 (chat): all pictures of the tree of the Barbarians, made on Tripo as those of the Dwarves, a little better but with
the look they have. What the Dwarves have is used again. First find what all civilizations share and put it in its place.

## Implementer report

- 365 cards are 133 pictures. Same code is not always same picture (Summon Mana, Meditation), other codes can be the same
  (Engineering and Spare Parts; the castles of Humans, Dwarves and Undead). So the pictures are compared, not the codes.
- `upgrade-cli.js share` and the library `content/ui/upgrade-drawings/`; the own art of a building wins over it.
- The next levels of the Deathspire use the first drawing of the Citadel, as WBC2 does. The castles of all races shall show our own
  building in the end (T590); so shall the Fortress.
- 16 drawings on the page of Tripo Studio, one request at a time, GPT Image 2.5, 17 free pictures (the first Gladiators was too bare), no
  credits (42 before and after). Originals and prompts: `~/Projects/warlords-media/ui/card-style/barbarians/upgrades/`.
- The page asked to confirm an age over 18 for the naked figures of the Berserker. Not confirmed. Berserker, Training and Gladiators
  were drawn dressed, from the text and two finished cards, without the WBC2 picture.
- The King is the drawing of T623. The owner did not like it there, before seeing the original beside it.
- Prompts are in `art/concepts/barbarians/upgrades/`: `barbarian-king-prompt.txt` is the pattern, `drawings.tsv` the texts.

## Review

Self-review by Claude: each drawing seen beside its original. No independent reviewer ran.
