---
id: T646
title: The Basilisk drawn again, the same lizard as the Orc Titan
status: done
implementer: claude
reviewer: owner
branch: claude/T646-basilisk-redesign
depends_on: [T637]
area: [art]
scope: [content/art/shared-parts.json, content/art/minotaurs/**, art/concepts/minotaurs/**, tasks/T637-*, tasks/T646-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner, 2026-12-29 (chat), on the views of T637: "So o basilsk me parece meio feio e desposproporcional eu trabalharia ele melhor e o
restante esta ok". The other five units are approved; the Basilisk is drawn again from the concept on.

## What was wrong

Drawn too literally after a picture of 2002: snout of an anteater, head a third of the body, short thick legs, belly on the ground, heaps of
round lumps, two loose cones on the shoulders.

## Implementer report

- `concept/option-b` Stone monitor, `option-c` King of serpents, `option-d` Living rock, all v001 and in review; prompts from
  `art/concepts/minotaurs/basilisk/write_options.py`. All ask for the proportions of a Komodo dragon: head one fifth of the body, a neck, legs with joints.
- Tripo Studio, GPT Image 2.5, three pictures at cost 0. Option A stays as an older version; `concept/body` and `views/body` of T637 are of option A and will be replaced.
- Open: no battle pictures yet, they come for the chosen option; the blue is duller than asked in all three; D has a lump under the belly and a smudged foot.
- Checks: the three sheets looked at, `art-cli.js validate`, art tests of the Hub. No independent reviewer ran.

## Option E

- Owner, 2026-12-29 (chat): the Basilisk must at least resemble the lizard of the Titan of the Orcs, whose concept is being made (T633).
- `concept/option-e` v001, "Kin of the Orc lizard": `option-e-sheet-2.txt`, only the sheet of the Orc Titan as reference. The first try
  (`option-e-sheet.txt`) stayed too near to option D and is not in the Hub. Three points differ on purpose: athletic build, big red eye, blue on the back.
- Open: more blue; if T633 changes its lizard, the Basilisk has to follow.

## The same lizard

- Owner, 2026-12-29 (chat): "USA o mesmo baselisco do tital mas menos obviame te e com a listra Nas costas", read as: the same basilisk as
  the Titan's, but smaller, of course, and with the stripe on the back.
- `concept/option-e` v002 (sheet and battle), `concept/body` v002, `views/body` v002, all in review: `option-e-sheet-3.txt`, `option-e-battle.txt`,
  `body-views.txt` and its fix (tail seen end-on at the back), `publish-e.sh`. Right side is the left one mirrored.
- `content/art/shared-parts.json`, group `stone-lizard`: one mesh, bones and clips for both. The session of T633 agreed and draws no lizard of its own.
- The stripe takes the colour of the player: on the model it has to be a mask of its own, so that the Titan can go without it.
- Known: in the battle the pale beam leaves the snout, not the eye; that is for the effect to decide.
- Tripo Studio, five pictures in this round and the one before it, all at cost 0.
- Checks: sheet, battle and four views looked at; `art-cli.js validate`; tests of art and shared parts. No independent reviewer ran.
- Approved by the owner on 2026-12-29 (chat): "aprovado o basilisco, pode seguir pro 3D"; registered in T655 with `approve-e.sh`.
