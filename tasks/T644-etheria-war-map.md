---
id: T644
title: Etheria as a war map in the way of WBC2, with castles, banners and what can be attacked
status: review
implementer: claude      # session opened by the owner, 2026-12-29
reviewer: claude
branch: claude/T644-etheria-war-map
depends_on: [T636]
area: [hub, art]
scope: [hub/**, art/models/world/etheria/**, content/world/etheria/**, tasks/T644-*, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: Open /world/provinces, attack a few provinces and say if banners, stars, sword and the new map stay
---

## Goal

Owner, 2026-12-29, in four rounds: the campaign as a war map, with castles at the capitals. Names of the regions hidden at first, behind a
small menu. Every province on the border of the lands can be attacked. Last round, after seeing troops, grey distance and a drawn map: not
liked. As in WBC2: the banner of the race that holds a province, a glitter on what can be attacked, no fog, the lands of the other races
visible, and a map that still is a map but more real and less cartoon.

## Requirements

1. The map is a print of the real-looking land on an old sheet; its coasts are those of the 117 provinces.
2. Each capital has the castle of its race; each province somebody holds has a banner of that race.
3. What the chosen race can attack glitters with stars; the chosen province has the turning sword.
4. An attack takes the province; then the other races move, with the chances of WBC2. A list says who holds what.
5. Names of the regions are off at first; the menu "View" turns on names, colours, banners, stars, and changes race and picture.

## Acceptance checks

- [x] `hub/test/war-table.test.js`: start, borders, taking from another race, moves of the others, undo, memory.
- [x] `hub/e2e/provinces.spec.js`: banners, stars, sword, attack, list, undo, menu, reduced motion. Each failed first.
- [ ] The owner sees it.

## Implementer report

- WBC2 was read for this: `reverse-engineering/notes/campaign.md`, "What the map draws". The rules are `hub/public/components/war-table.js`.
- Pictures: free ones of Tripo Studio (castles, banners after those of WBC2, sword) in `~/Projects/warlords-media/world/etheria/war/`;
  `art/models/world/etheria/war.py` makes `content/world/etheria/war/` from them and from the satellite picture of T631.
- Decided here, not by the owner: the colours of the banners are those of the castles, not of WBC2; the other races spare capitals and the
  race that has just attacked, so that nobody drops out while there are no battles.
- No battle yet: what is attacked is taken. The table stays in the browser (`localStorage`), not in `content/`.
- The map moves at 60 frames a second with 128 stars, without a graphics card; filters on banners took it to 20, so shadows are in the pictures.
- Unit 414 pass. e2e in five parts: 238 pass, 4 failed in `flow`, `flow-building`, `flow-levels`, one did not run; by file they all pass, as in the rounds before.

## Review

No independent critic ran.
