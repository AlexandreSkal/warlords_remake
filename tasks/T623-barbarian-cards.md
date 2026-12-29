---
id: T623
title: Cards of the Barbarians in the painted style of the Dwarves
status: done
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
waiting_on: none
owner_action: Look at the new Barbarian King (v004) on /production/art/ui/card-pictures or in the tech tree of the Barbarians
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

## Third round

- Owner: draw again, look at the cards of the Humans and the Dwarves, improve; only the spear thrower. The Barbarian King is refused.
- Missing against the set: warm low sun on the subject, one dark simple mountain, a larger figure seen from below, gear close to the body.
  The references are now the Dwarf Crossbow and the human Squire first, then the design sheet; the prompt is `card-prompt.txt` (pose A).
- v003: A, the pose of WBC2; C, on guard with both hands on the spear. B (walking, spear on the shoulder) failed twice with a
  plain service error and was left. The tip of the spear touches the upper edge on both: give it air on the chosen one.
- Five requests, no credits. The other upgrades were drawn meanwhile in T625, with the refused King in place.

## Fourth round

- The owner approved A. C is broken: shield strapped at the elbow, bracer on the elbow too; I had missed it. Look at every joint and
  strap of a drawing before proposing it.
- `card_air.py` gave A 170 pixels of sky and the end of the spear; it is the card of the Barbarian in `content/ui/pictures/`.
- Barbarian King, as the owner described: long hair, no beard, face paint of the spear thrower. An edit of our own painting
  (`upgrades/barbarian-king-prompt-2.txt`), so only the head changed. It takes the place of the old one (`PBAR`). No credits.

Both approved by the owner (chat, 2026-12-29).
