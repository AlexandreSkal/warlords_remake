---
id: T623
title: Cards of the Barbarians in the painted style of the Dwarves
status: review
implementer: claude
reviewer: owner
branch: claude/T623-barbarian-cards
depends_on: [T622, T553, T587]
area: [art]
scope: [content/art/ui/card-pictures/**, content/art/barbarians/**, art/concepts/ui/card-style/**, art/concepts/barbarians/**, tasks/T623-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the second Barbarian (v002) and at the Barbarian King (v001) on /production/art/ui/card-pictures; if they are good, the other cards are drawn the same way
---

## Goal

Owner, 2026-12-29 (chat): everything of the Barbarian approved (T-pose, views, spear, shield, base prompt of the race). Then its
picture, and all upgrade cards of the Barbarians in the style of the Dwarves; two samples first, to approve.

## Implementer report

- The approvals are written down; the steps `gear` and `views` are done.
- Samples, GPT Image 2.5 on the page of Tripo Studio, no credits, 20 of 100 free pictures used: the card of the Barbarian (new
  class place `infantry-barbarians`) and the upgrade Barbarian King after WBC2 (`PBAR`). The Barbarian was cropped to the scale
  of the Dwarves. Not in the game: nothing is in `content/ui/pictures/` yet.
- Drawings and references: `~/Projects/warlords-media/ui/card-style/barbarians/`.
- Left after the approval: 19 drawings for the other upgrades (steps I, II, III share one). Eyrie level, Income and Trade have the
  same WBC2 picture as the Dwarves, so their paintings can be used again: 16 new ones.
- The buildings that sell these upgrades have no art yet, so the pictures have no Flow to live in: decide where they go first.
- No independent reviewer ran.

## Second round

- The owner refused the first Barbarian: pasted before a background, artificial. Two causes: the strict front of the concept was
  the first picture, so it was copied (the Dwarves had a 3D model in a pose); and a spear thrower is an archer (`missile` in the
  balance), not infantry, so the fire yard was the wrong place.
- v002: pose from the WBC2 icon (`ABIX`), the concept only as a design sheet, the Dwarf Crossbow as card of the class.
- A second one, about to throw, was refused by the safety filter of the model and not tried again. 22 of 100 free pictures used.
