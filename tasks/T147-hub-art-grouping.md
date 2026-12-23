---
id: T147
title: One card per item on the unit art page, with a version picker
status: done
implementer: claude
reviewer: claude
branch: claude/T147-hub-art-grouping
depends_on: [T140]
area: [hub, art]
scope: [hub/public/pages/art-unit.js, hub/public/art-data.js, hub/public/style.css, hub/e2e/**, hub/README.md, art/pipeline/README.md, content/art/dwarves/dwarf-infantry/**, tasks/T147-hub-art-grouping.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-23): the unit art page is disorganised. It shows every
tier and version at once (four assembled models, axe and axe-t2, two helmets,
v001 beside v003). Show one of each item, the latest, and reach the others
from a dropdown. This replaces the side-by-side view of T140.

## Requirements

1. One card per item. `<item>-t<N>` (gear tier) and `<item>-tripo` (Tripo take)
   join the card of `<item>`; different attacks keep their own cards.
2. A card shows one version: the latest that did not fail its own check. A
   dropdown lists every version of every tier in the card. The label says
   which version is approved, and Approve acts on the one shown.
3. History and Compare cover the whole card, so tier 2 can be compared with
   tier 1.
4. Full unit holds the WBC2 original, the character concept and the assembled
   model, each once. They are not repeated in the sections below.
5. Views shows all its pictures. Views and Model have a place for each concept
   item (body, axe, helmet, shield), also when it is still missing.
6. Dwarf Infantry gets views of the axe, helmet and shield.

No file, slot name or manifest format changes.

## Acceptance checks

- [x] New browser tests fail before the change and pass after it.
- [x] Checked on the real Dwarf Infantry page, wide and narrow.

## Implementer report

- Grouping is by slot name in `art-unit.js`; no file, slot or manifest moved.
  Dwarf Infantry goes from 21 cards and 4 extra models in Full unit to 17
  cards, three of them new views.
- Tests: eight browser tests were rewritten or added and failed on the old page.
  Unit 183/183, browser 156/156.
- Checked the real Dwarf Infantry page at 1500 and 390 px: no sideways scroll,
  no console errors.
- Axe, helmet and shield views are Blender renders of the current tier-1 models,
  in review; no credits used. They were not the input of those models. The
  shield is `soft_fail`: its back repeats the front and has no grip.
- The overview page still counts slots, not cards, in its progress.

## Review

No independent reviewer ran. The owner approved the merge (2026-12-23).
Afterwards, `concept/option-<x>` (T145) was kept from getting empty Views and
Model cards.
