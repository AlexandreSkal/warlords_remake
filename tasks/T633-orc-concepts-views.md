---
id: T633
title: Concepts, T-poses and views of all units and buildings of the Orcs
status: in-progress
implementer: claude
reviewer: owner
branch: claude/T633-orc-concepts-views
depends_on: [T627, T630]
area: [art]
scope: [content/art/orcs/**, content/ui/pictures/orcs/**, art/concepts/orcs/**, tasks/T633-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-29 (chat, by voice): work on the Orcs: all concepts, T-poses and views, the buildings as well and all technologies, on
Tripo, with the approach of the Barbarians and the Humans; say when all of them are done.

## Decisions

- Pictures: GPT Image 2.5 on the page of Tripo Studio, free ones only (1000 a month now), one after another in an own tab, as in T620 to T630.
- One option each, `option-a` (Fiel), as in T627. Everything goes to the Hub as **review**: self-approval was only for T607 and T627. The owner
  asked for concept and views in one go, so the views are drawn from concepts not approved yet; no art step is marked.
- The base prompt is a draft (`art-cli.js prompt orcs --draft`); only the owner approves it.
- Units: Kobold, Goblin, Orc, Goblin Shaman, Wolfrider, Ogre, Troll, Gobshooter, Giant, Titan, Orc Hero. The Harpy is in `dwarves/aaha`; the
  Basilisk is drawn in T629; the Giant Bat belongs to the Undead.
- Buildings: Orchold with five levels, Battleyard, Goblin Tower, Beast Pit, Hovel, Prison, Shaman's Hut, Totem, Tower, walls. The Eyrie is shared.
  Building stages come later.
- Technologies: 22 of 22 cards had a picture already (T626); the levels of the Orchold get our own building (T590).

## Use of the Tripo page

T620 says: one request at a time, no queue or schedule on the page, because the terms of Tripo forbid automated access.
Until 22:19 on 2026-12-29 this task broke that: a script (`all.sh`) sent lists of drawings in the background, one after another.
It is retired. From then on each drawing is sent by itself and looked at before the next one.
