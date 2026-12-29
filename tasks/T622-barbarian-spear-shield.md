---
id: T622
title: Spear and shield of the Barbarian apart from the body
status: review
implementer: claude
reviewer: owner
branch: claude/T622-barbarian-spear-shield
depends_on: [T621]
area: [art]
scope: [content/art/barbarians/barbarian/**, art/concepts/barbarians/**, tasks/T622-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the spear and the shield of the Barbarian
---

## Goal

Owner, 2026-12-29 (chat): "pode fazer a lança e o escudo separados" (step `gear`, second half; the T-pose is T621).

## Context

- Pieces and views come from the approved sheet, `concept/option-a` v001. A shield needs its back too.
- Each piece is drawn with all its views in one picture, so that they match, then cut. Prompts: `gear-shield-prompt.txt` and
  `gear-spear-prompt.txt` in `art/concepts/barbarians/barbarian/`, after the base prompt of the race (still a draft).

## Implementer report

- In the Hub, Barbarian: `concept/shield`, `concept/spear`, `views/shield` and `views/spear` v001, all waiting for the owner.
- GPT Image 2.5 on the page of Tripo Studio, no credits: 3 pictures, 18 of the 100 free ones used so far.
- The first shield came 34 percent too wide against the sheet (3.26 long to 1 wide, the sheet has 4.37). It was drawn again with the
  first one squeezed as a guide; the rest (7 to 12 percent) was put right by scale.
- The spear came too thick (14 to 1, the sheet has 18.2) and was made thinner by scale, factor 0.76, not drawn again.
- `cut_gear.py` cuts, stands and measures. Mirrored: the right side of both and the back of the spear.
- The steps `gear` and `views` are not marked done: the T-pose, the pieces and the views wait for the owner.
- Checks: views looked at side by side, `art-cli.js validate`, Hub art tests. No independent reviewer ran.
