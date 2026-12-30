---
id: T682
title: Eyrie of the Dwarves, "Do everything": the picture on the cards
status: review
implementer: claude
reviewer: owner
branch: claude/T682-eyrie-do-everything
depends_on: [T467, T587]
area: [art]
scope: [content/art/dwarves/eyrie/**, tasks/T682-*, PROGRESS.md]
validation: [manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: look at the card of the Eyrie at /production/art (dwarves/eyrie, picture/card v001) and say if it should be drawn again
---

## Goal

"Do everything" of the Hub (owner, 2026-12-30) for `dwarves/eyrie`. All eight art steps were done and approved by the owner;
only `picture/card` was open.

## Implementer report

- `picture/card` v001 (painted in T587) was already in the game and waited for approval. It went to the reviewer first and
  passed, so nothing was drawn again. No Tripo credits, no image, no file of the game changed: no Unreal build needed.
- `content/ui/pictures/eyrie.png` is the same file as the approved `card.png`; `human-eyrie.png` is a copy of it too.

## Review

`art-reviewer`, 2026-12-30: pass, nothing refused. Remarks, none blocking:

- The grey bald patches under the edge of the nest are missing, and the rock is lighter than in the concept.
- The card is older than the rule that a building drawing begins with the WBC2 picture. If it is drawn again, put `wbc2:BAE0`
  first in `cards.tsv`, ask for the patches, more overhang and darker rock, and copy the result to `human-eyrie.png`.
- Only a person can judge the very golden nest and the look inside the golden border in a match.
