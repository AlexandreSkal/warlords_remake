---
id: T626
title: The upgrade pictures of all civilizations
status: review
implementer: claude
reviewer: owner
branch: claude/T626-all-upgrade-pictures
depends_on: [T625]
area: [art]
scope: [content/ui/upgrade-drawings/**, content/ui/pictures/**, content/art/humans/palace/**, art/concepts/*/upgrades/**, art/pipeline/README.md, tasks/T626-*, PROGRESS.md]
validation: [unit, e2e, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /races/<race>/tech-tree and say which pictures should be drawn again
---

## Goal

Owner, 2026-12-29 (chat), after the pictures of the Barbarians (T625): go on and do it for ALL civilizations.

## Implementer report

- 89 WBC2 pictures were missing. 88 have their drawing (Star of Sartek and Daemonic Sight are one picture and share one); the 89th, the
  Palace, shows our own building at levels 2 to 5 (T590), four drawings.
- 33 free pictures of the page (44 to 77 of 100), no credits: 13 cards one by one, the others four on a sheet, because the free
  pictures left were fewer than the cards. The sheets are cut into squares of about 500 pixels; the match shows 256.
- Drawn dressed and without the WBC2 picture attached, because it shows naked or butchered people: Gate, Stormcall, Earthpower, Iron Fist,
  Shaman, Iron Clad Horns, Hand of Sartek, Feast of Garok, Harpy Hag, Summoning, Zephyr, Lore, Black Ward, Faerie Blade. These are the
  least like the original, Iron Clad Horns most of all.
- Codex ImageGen, the usual way, was tried first for the rest: at its image limit, nothing was drawn with it.
- The sheets, prompts and single drawings: `~/Projects/warlords-media/ui/card-style/all-upgrades/`.

## Review

Self-review by Claude: each drawing seen beside its original. No independent reviewer ran.
