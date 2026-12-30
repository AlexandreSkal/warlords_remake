---
id: T629
title: Concepts of the Minotaurs after the myth, the common Minotaur again
status: review
implementer: claude
reviewer: owner
branch: claude/T629-minotaur-concepts
depends_on: [T603, T627]
area: [art]
scope: [content/art/minotaurs/**, art/concepts/minotaurs/**, tasks/T629-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the six concepts on the art page of the Minotaurs and approve them or say what to change; read and approve the base prompt on /races/minotaurs/reference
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

## Pictures

- GPT Image 2.5 on the page of Tripo Studio, one request at a time, asked for by the owner. The owner raised the plan (1000 free pictures a
  month); every picture was sent only at cost 0, no credits spent.
- Several sessions shared the account: the history of the page is common, so a picture is found by the tag `T629 <name>` at the start of its prompt.
- Drawings of the sheet: Minotaur 3 (the second is used), King 4, Hero 2, Shaman 2, Basilisk 2, Titan 2. Battles were corrected by editing.
- `art/concepts/minotaurs/publish.sh` puts them into the Hub; the big pictures are in `~/Projects/warlords-media/minotaurs-concepts/`.

| Unit | Refused on the way | Small faults left |
|---|---|---|
| Minotaur | ears and horns of an ox, modern shorts | - |
| King | calm ox face, small axe, a leg cut off | from above the axe hides one hoof |
| Hero | calm ox face, plain back of the banner | boots in place of hooves on the two common Minotaurs of the battle |
| Shaman | face of a deer | two Minotaurs in the battle, not three |
| Basilisk | too little blue | two spear throwers, not three |
| Titan | dull blue, two flails each | the bearers still wear boots |

## Differences from WBC2

Hooves on all; a leather kilt on the common Minotaur in place of green breeches; blue cloak of the Hero is ours, the maze line too.

## Next

After the approval: `concept/character`, then T-pose, gear and views. The Minotaur in the game keeps his old model until then; when the new
concept is approved his steps 3 to 10 are done again.

## Review

Self-review by Claude: every sheet and battle looked at. Tests `race-style`, `race-reference` and the art tests of the Hub, `art-cli.js validate`.
No independent reviewer ran.
