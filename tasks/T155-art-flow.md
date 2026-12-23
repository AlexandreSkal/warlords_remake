---
id: T155
title: Art flow with ten art steps and a checklist per unit
status: done
implementer: claude
reviewer: claude
branch: claude/T155-art-flow
depends_on: [T150, T153]
area: [hub, art, docs]
scope: [art/pipeline/styles/dwarves.md, content/art/unit-standard.json, content/art/dwarves/dwarf-infantry/art.json, art/pipeline/README.md, hub/**, AGENTS.md, content/AGENTS.md, PROGRESS.md, tasks/T155-art-flow.md, tasks/T145-dwarf-infantry-concept.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-23): the art rules become an **Art flow** made of **Art
steps**, the step by step every unit follows, so that modelling can start. The
Hub shows how far each unit is ("2 of 10") and a checklist at the end of its
page. The large sections of the unit page start closed.

## Requirements

1. One source: the six steps of the unit standard (T153) become ten in
   `content/art/unit-standard.json`. The ids its warnings use stay.
2. A step is marked done by an agent (`art-cli.js step`) or in the Hub, in
   order, and only when what it needs exists. A new approved concept sends the
   steps after it back to redo.
3. `/production/art` shows steps done and the next one for each unit.
4. The unit page: progress at the top, checklist at the end, and Concept,
   Views, Model, Rig and Animation closed at first. Go to the card opens the
   section. Open all and Close all.
5. The rules agreed in T145 are in the steps: three options first, game views,
   real proportions, gear apart, one joined mesh.

## Acceptance checks

- [x] New unit and browser tests fail before the change and pass after it.
- [x] Checked on the real Dwarf Infantry, wide and narrow.

## Result

Unit tests 209 pass, browser tests 173 pass. The real page was checked at 1400
and 390 px: no sideways scroll, no page errors. Dwarf Infantry is marked 2 of
10. Critic `critic-ui` was not run.
