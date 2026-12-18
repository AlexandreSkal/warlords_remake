---
id: T097
title: Show the WBC2 campaign map of Etheria in the Hub with region bonuses
status: done
implementer: claude      # session opened by the owner, 2026-12-17
reviewer: claude
branch: claude/T097-etheria-map
depends_on: []
area: [hub, data]
scope: [reverse-engineering/scripts/**, reverse-engineering/README.md, reverse-engineering/notes/**, hub/**]
validation: [unit, e2e]
critics: [critic-data, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-17: in WBC2 each region of the campaign map gives a bonus once
conquered. The Hub shows that map; clicking a region shows its bonus, tribute,
home race, neighbours and battle rules, and where each race lives.

## Context

- `game-files/wbc2/Data/Etheria.cmp`: 67 records of 0x104c bytes (loader
  FUN_00578000). Name 0x00, description 0x40, centre x,y 0x140, owner 0x144
  (FUN_005786d0), capital flag 0x146, home race 0x14a, neighbours 0x158
  (count 0x168, FUN_00578830), tribute 0x1040 (FUN_00578970), bonus type
  0x1042 and value 0x1044 (type 11 unlocks Army.cfg unit by index,
  FUN_00578c30), unknown short 0x1048 (FUN_005789b0).
- `Data/Etheria.prv`: 800x600 region index map stored column by column
  (255 = no province). `English/Etheria.cfg`: names, descriptions, scenario
  rules and victory conditions. Bonus texts: Game.txt [0683]-[0706] (type
  0-23); capitals: [0794+race] "Allows you to lead the ...".
- Map art: `GlobalPict`/`English/Text/Camp_BG_on.bmp`, 800x600.

## Requirements

1. `parse_campaign.py` writes `extracted/campaign.json` and the map and
   region images (generated, gitignored).
2. Hub page lists under World: the map, hover highlights a region, click
   shows its details; a legend shows where each race lives; keyboard and
   list access for every region.

## Acceptance checks

- [x] Extractor test with a synthetic record fails first.
- [x] Hub unit and e2e tests for the page (fixture data).
- [x] Real data served on pc-gamer and checked on screen.

## Implementer report

- `reverse-engineering/scripts/parse_campaign.py` and `test_campaign.py`
  (synthetic records and a column-major region map; failed before the
  script existed). Layout and evidence in `reverse-engineering/notes/campaign.md`.
- Hub: `/world/etheria` (`hub/public/pages/etheria.js`), dataset `campaign`
  in the reference library, images at `/reference-assets/campaign/`.
  Hover highlights, click or the province list shows name, description,
  race at the start, capital, bonus, tribute, battle rules, victory and
  neighbours; race legend with capitals; `?province=` deep link.
- `e2e/etheria.spec.js` failed without the page, passes with it. Unit 120/120.
  Full e2e: 120 passed, 1 failed in `catalog.spec.js:6` (expects 12 race
  cards, gets 13): it fails the same way on main since T092 added Common.
- Real data: 67 provinces, 12 capitals, all bonuses resolved; page checked
  in a browser at 1400x900 against the real extracted data.

## Review

Only self-review ran (owner-opened Claude session); no independent reviewer.
