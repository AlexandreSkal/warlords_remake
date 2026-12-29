---
id: T629
title: Concepts of the Minotaurs after the myth, the common Minotaur again
status: blocked
implementer: claude
reviewer: owner
branch: claude/T629-minotaur-concepts
depends_on: [T603, T627]
area: [art]
scope: [content/art/minotaurs/**, art/concepts/minotaurs/**, tasks/T629-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say where the pictures are drawn, the free ones of Tripo Studio are used up
---

## Goal

Owner, 2026-12-29 (chat): concepts of the Minotaurs drawn on Tripo, by the standard of the other units, faithful to WBC2 and a little
modern where possible. They must look like the minotaurs of the myth, not like buffaloes. The common Minotaur, already in the game, is
refused for that reason: its concept is made again.

## Context

- Cause: the base prompt asked for "a real highland bull", hair on the whole body, hanging ears, calm wet eyes and some fat.
- Units: Minotaur (again), Minotaur King, Minotaur Hero (`minatour-hero`), Shaman (`horned-skull`), Basilisk, Titan. The Sheep is a
  plain animal and is left for later; the Thrall has its concept (T627).
- One option each, `option-a` (Fiel), a sheet and a battle, as in T627. They go to the Hub as review: self-approval was only for T627.
- WBC2 gives the common Minotaur and the Shaman human feet, the King and the Hero hooves. Here all have hooves. No tail, as before.

## Done

- `reference.json`: background and base prompt written again. It is a draft, the owner has not approved it; its four proofs are of the old text.
- `style.json`: body, face guide, sources, palette and rules.
- `art/concepts/minotaurs/write_prompts.py` and, for each unit, the parts and the two prompts. Reference pictures are in
  `~/Projects/warlords-media/minotaurs-concepts/refs/`.
- Checks: tests `race-style` and `race-reference`, 19 pass; `art-cli.js validate`.

## Blocked

No picture is drawn yet. 100 of 100 free pictures of Tripo Studio are used (it counts by month, the page does not show the day). Now one costs
20 credits, 30 in 4K (Nano Banana 2: 10); the account has 42. Nothing was spent. At least 12 pictures are needed.

## Next

Minotaur sheet first; seen and right, it is image 3 for the King, the Hero and the Shaman. Then the others, then the battles.
