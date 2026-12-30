---
id: T646
title: The Basilisk drawn again, three new options
status: review
implementer: claude
reviewer: owner
branch: claude/T646-basilisk-redesign
depends_on: [T637]
area: [art]
scope: [content/art/minotaurs/**, art/concepts/minotaurs/**, tasks/T637-*, tasks/T646-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Choose one of the options B, C, D or E of the Basilisk on its art page, or say what to change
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
