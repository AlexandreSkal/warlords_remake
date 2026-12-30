---
id: T637
title: T-pose, gear and views of the six Minotaur units
status: done
implementer: claude
reviewer: owner
branch: claude/T637-minotaur-tpose-views
depends_on: [T629]
area: [art]
scope: [content/art/minotaurs/**, art/concepts/minotaurs/**, tasks/T629-*, tasks/T637-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
---

## Goal

Owner, 2026-12-29 (chat): "aprovado todos, pode seguir pra pose em T e vistas". The six concepts of T629 are approved.

## Implementer report

- `views/approve.sh`: `option-a` and `concept/character` approved for the six units, steps `options` and `concept` marked done.
- In review, no step marked done: `concept/<piece>` and `views/<piece>` (front, left, back, right) of
  Minotaur `body`, `flail`; King `body`, `axe`; Hero `body`, `axe`, `standard`; Shaman `body`, `staff`; Basilisk `body`;
  Titan `body` (skull and wagon), `wheel`, `bearer`. The body and flail of the old Minotaur stay as older versions.
- Tripo Studio, GPT Image 2.5, one 4K sheet for each piece, every one sent at cost 0; no credits spent. Prompts: `art/concepts/minotaurs/views/`.
  `cut.py` cuts the sheets (tools of T630), `publish.sh` puts them in the Hub. Sheets: `~/Projects/warlords-media/minotaurs-concepts/views/`.
- Corrected by an edit (`*-fix*.txt`): King (arms hung down), Hero (blue stain on the chest, hoof like a shoe), Shaman (violet mane, two hooves
  in profile), Basilisk (front and back in perspective), cauldron (wagon turned wrong in the side view, horns missing at the back).
- By script: arms of front and back have one length; one height for all views of a body. Mirrored sides: back and right of flail, axes and
  wheel; left of the standard; right of the staff, the Basilisk and the cauldron.
- Known: the big horns of the cauldron are a little shorter in the back view; ropes of the Titan are not drawn, they are made in Blender between wagon and bearers; the wheel has the same hub on both sides.
- Checks: every sheet and view looked at, faces, hands and hooves enlarged; `art-cli.js validate`; art and race tests of the Hub.
  No independent reviewer ran.
- The base prompt of the race is still a draft: the approval in the chat was taken for the concepts only.

## Approval

Owner, 2026-12-29 (chat): all but the Basilisk approved (`views/approve-views.sh`); the Basilisk is drawn again in T646. The base prompt is still a draft.
