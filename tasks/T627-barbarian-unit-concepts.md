---
id: T627
title: Concepts of all other units of the Barbarians, approved by the agent
status: done
implementer: claude
reviewer: owner
branch: claude/T627-barbarian-unit-concepts
depends_on: [T621, T623]
area: [art]
scope: [content/art/barbarians/**, content/art/ui/card-pictures/art.json, art/concepts/barbarians/**, agents/profiles/claude-manual.md, tasks/T623-*, tasks/T627-*, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: Look at the five concepts on the art page of the Barbarians and say which ones should be better
---

## Goal

Owner, 2026-12-29 (chat): the concepts of all other units of the Barbarians in the same style and with the same criteria as the
Barbarian; the agent looks at them, criticises and approves them itself; at the end the owner reviews and asks for improvements.

## Context

- Without art: Thrall, Reaver, Rider, War Dog, Titan. The Minotaur (`minotaurs/minotaur`), the Eagle (`dwarves/aaeg`) and the Pegasus
  (`humans/pegasus`) have an approved concept already and serve this race too. The balance data has no hero of the Barbarians.
- Self-approval holds for `concept/*` of these five, in this task only.
- As for the Barbarian: one option, `option-a` (Fiel), with a sheet of three views and a battle; the front of the sheet is the concept.
- Pictures from GPT Image 2.5 on the page of Tripo Studio, free ones only, one after another. 80 of 100 were used before.

## Criteria

1. Every part of `wbc2-details.md` is there. 2. Modern quality, muscular, real materials. 3. One people with the Barbarian.
4. Anatomy, joints, straps and hands are right (the owner refused a card for a shield at the elbow). 5. The three views agree.
6. Blue only where the team colour is. 7. It reads from far away.

## Approved by the agent (2026-12-29)

| Unit | Drawings of the sheet | Refused on the way | Small faults left, only in the battle picture |
|---|---|---|---|
| Thrall | 1 | - | a third man half hidden behind the log; bodies slimmer than on the sheet |
| Reaver | 3 | modern jeans, twice | - (drawn again in v002) |
| Rider | 1 | battle: an arm that ended in fur | from behind the gold band is on the right arm |
| War Dog | 2 | too little blue, row of plates too long | - |
| Titan | 3 | one or two blue bands from view to view | some spear throwers without a spear |

## Implementer report

- Each unit has `concept/option-a` and `concept/character` approved, steps `options` and `concept` done (2 of 10).
- `art/concepts/barbarians/<unit>/`: parts, prompts and corrections; `write_prompts.py` made the first prompts, `cut_sheets.py` the
  files of the Hub (they run in `~/Projects/warlords-media/barbarians-concepts/`, where the big drawings are).
- 19 free pictures, no credits: 99 of 100 used on the account after the second round. One reference got stuck while loading; nothing was sent then.
- Checks: every sheet and battle looked at, doubtful places enlarged; `art-cli.js validate`; the art tests of the Hub. No independent
  reviewer ran.

## Second round

- Owner: a bigger axe for the Reaver. v002: the head nearly twice as large, as in WBC2, and a battle with the new weapon.
- The owner accepted it (2026-12-29); T-pose and views follow in T630. The other four still wait for the owner.
- Owner, 2026-12-29 (chat): "Voce twrminou o concept, t position e views para todas as unidades bases [...] se sim pode ir para o 3D". Taken as approval; done.
