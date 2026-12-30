---
id: T633
title: Concepts, T-poses and views of all units and buildings of the Orcs
status: done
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
  Basilisk is drawn in T646; the Giant Bat belongs to the Undead.
- Buildings: Orchold with five levels, Battleyard, Goblin Tower, Beast Pit, Hovel, Prison, Shaman's Hut, Totem, Tower, walls. The Eyrie is shared.
  Building stages come later.
- Technologies: 22 of 22 cards had a picture already (T626); the levels of the Orchold get our own building (T590).

## Use of the Tripo page

T620 says: one request at a time, no queue or schedule on the page, because the terms of Tripo forbid automated access.
Until 22:19 on 2026-12-29 this task broke that: a script (`all.sh`) sent lists of drawings in the background, one after another.
It is retired. From then on each drawing is sent by itself and looked at before the next one.

## Shared parts (T645)

- The Goblin Shaman stands on the body of the Goblin; the goblin on the Gobshooter is the Goblin himself, not drawn twice.
- The wolf is bare: hide pad, girth and neck strap are pieces still to draw or to make in Blender.
- The lizard of the Titan is `minotaurs/basilisk`, `views/body` (T646), group `stone-lizard`. Girth, iron sheets and skulls stay pieces of the Titan.

## Implementer report

- In the Hub as review: 11 units (sheet, battle picture, T-pose, sides, gear) and 10 buildings (sheet, picture in the game, sides), the
  Orchold with levels 2 to 5. The four cards "Orchold Level 2 to 5" show our own building; all 22 cards of the race have a picture.
- About 85 free pictures of Tripo Studio with those drawn again, no credits. Prompts and scripts: `art/concepts/orcs/`.
- During the work the page began to call the model "GPT Image 2.5 Sunburst"; the cost stayed 0.
- Known faults, not drawn again:
  - sides of the Orchold 1, 2, 3 and of the Shaman's Hut are partly mirrored: `soft_fail` in the Hub, the sheet counts for the model;
  - the sheets of the Orchold 2 to 5 have no view from behind, only the sides show it;
  - battle pictures only: a Wolfrider with two shields and no sword, the Giant with the mace in his left hand and a green Barbarian beside
    him, goblins without a club, orcs of another design around the Titan, a shaman without his fan at the Shaman's Hut;
  - the Orc has a strip of cloth on both wrists in the T-pose, on the right one only in the sheet;
  - the Gobshooter has no right side: it is the left one mirrored, without the crank.
- Not done: building stages, 3D, voices, portraits of the hero, tack of the wolf. No art step is marked.
- No independent reviewer ran.

## Owner's approval

- Owner, 2026-12-30 (chat), after the report with the faults above: "Aprovado. Segue para Fazer Tudo e inserir o hub". Recorded by the agent on
  the owner's word: every concept, T-pose, gear, view and level card of the 21 pieces, and the steps `options`, `concept`, `gear`, `views`.
- Left in review on purpose, because their sides are mirrored and would spoil a 3D model: `views/body`, `views/level-2`, `views/level-3` of
  the Orchold and `views/body` of the Shaman's Hut. The next run draws them again.
- The Gobshooter stops after `concept`: as a machine it has no `concept/body`, which the step `gear` wants, so `gear` and `views` stay open.
- The base prompt is approved in the Hub only, by the owner or by the reviewer of a "Do the whole race" run.
- The run itself is started by the owner in the Hub (`/races/orcs`, "Do the whole race"): agents may not press it, and it needs a paired device.
