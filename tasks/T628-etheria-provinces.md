---
id: T628
title: Data of the 117 provinces of Etheria, owner, neighbours and the idea of each stage
status: review
implementer: claude      # session opened by the owner, 2026-12-29
reviewer: claude
branch: claude/T628-etheria-provinces
depends_on: [T618]
area: [data, hub, map]
scope: [content/world/etheria*, art/models/world/etheria/**, hub/**, content/art/ui/etheria-map/**, tasks/T618-*, tasks/T628-*, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-gameplay, critic-data]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at /world/provinces; comment on the provinces whose idea, defender or bonus should change
---

## Goal

Owner, 2026-12-29: the map of Etheria is approved (T618), "go on to the data of the provinces".

## Requirements

1. One record for each of the 117 provinces in `content/`: owner, who defends it, neighbours, bonus, tribute, idea of the stage.
2. The Hub shows them on the approved picture, and checks them.

## Decisions taken here, for the owner to turn over

- Only the 12 capitals have an owner at the start, as in WBC2. The others belong to nobody and are defended by the race of their
  realm on the new map. For some old provinces that is not the race of WBC2 (Frost Tribes: Dark Dwarves there, Barbarians here).
- Old provinces keep the text, bonus, tribute, rules and victory of WBC2; the 50 new ones have bonus and tribute chosen here, from the
  bonuses of WBC2. Every one of the 117 ideas is ours. `goal` is one of 11 kinds; the engine has none of them yet but the first.
- Neighbours by land come from the map (borders shorter than 25 pixels of 3072 do not count); 31 sea routes are chosen by hand in
  `plan.py`, `SEA_ROUTES`. Links of WBC2 over the sea that no longer made sense are gone.
- Not in the data: difficulty, order of the campaign, armies, battlefields.

## Acceptance checks

- [x] Unit tests failed first (no validator, route or page) and pass: `hub/test/campaign.test.js`.
- [x] e2e: `hub/e2e/provinces.spec.js`; the WBC2 page, whose map code is shared now, still passes `etheria.spec.js`.
- [ ] The owner sees the provinces in the Hub.

## Implementer report

- Data: `content/world/etheria.json`; `art/models/world/etheria/provinces.py` fills `at`, `climate`, `size`, `land`, `sea` and writes
  `etheria/map.jpg` and `etheria/regions.png`. It leaves what is written by hand alone.
- Hub: `/world/provinces`, `/api/world/provinces`, check in `hub/server/schema/campaign.js` (part of `node hub/server/schema/cli.js`).
- 234 land borders, 31 sea routes, all reached; one province with a single way in: Thunder Coast.
- Unit: 378 pass. e2e: 234 of 235 pass in three parts at once; `flow-levels.spec.js:29` failed in that run and passes alone, twice,
  here and on main.

## Review

No independent critic ran.
