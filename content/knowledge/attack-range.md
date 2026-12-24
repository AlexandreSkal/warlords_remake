---
title: Attack range of archers, towers and siege
area: Systems
order: 4
status: draft
sections: [/mechanics/combat]
---

## Summary

Studied on 2026-12-24 (T270) after the owner was shot by a Ballista that was not on the screen. In Age of Empires II and IV a bolt thrower does not outrange a defensive tower, and in Age of Empires IV its range was cut twice. Our values are those of WBC2, but on our map and view they reach far.

## Numbers

Range in the unit of each game. "Walk" is the time a plain foot soldier needs to cross it, which compares games of different scales; it is computed, without charge or upgrades.

| Game | Archer | Tower | Bolt thrower | Against buildings |
|---|---|---|---|---|
| Age of Empires IV, tiles | 5 (walk 4.0 s) | Keep 8 (6.4 s); wall tower 9 | Springald 7.5 (6.0 s) | Mangonel 8, Bombard 10, Trebuchet 16 |
| Age of Empires II DE, tiles | Crossbowman 5 (5.2 s) | 8 (8.3 s) | Scorpion 7 (7.3 s) | Mangonel 7, Bombard Cannon 12 |
| Warcraft III | Rifleman 40, 60 upgraded | Guard 70, Cannon 80 | none | Mortar Team 115 |
| Warlords before T272, cells | Crossbow 10 (6.6 s) | 12 (7.8 s) | Ballista 14 (9.0 s) | Catapult 14, Mortar (a building) 16 |
| Warlords with cells of 1.4 m | 10 (4.6 s) | 12 (5.5 s) | 14 (6.3 s) | the same |
| Now: same, Ballista 11 | 10 (4.6 s) | 12 (5.5 s) | 11 (5.0 s) | the same |

A Warlords unit strikes one cell beyond its value; the times count it.

## Lessons from reference games

- **Age of Empires IV, bolt thrower**: the Springald went from 10 to 8 tiles in the siege update of season nine, the update in which its bolts began to pierce several units, as those of our Ballista do. Patch 13.1 took it to 7.5. The same siege update cut the Mangonel from 9 to 8 and the Culverin from 12 to 10.5.
- **Who outranges a tower**: in all three games it is the weapon against buildings (Trebuchet, Bombard, Mortar Team).
- **Sight**: a Mortar Team shoots 115 and sees 140 by day. In the data of Age of Empires IV the Springald, the Keep and the Crossbowman also see farther than they shoot. In WBC2 a Ballista sees 10 cells and shoots 14, so it needs somebody in front; the program lets it shoot at whatever its side sees.

## What was wrong in ours

1. The distance: the view starts 35 m wide and a Ballista strikes at 30 m.
2. The order: the Ballista outranges the Tower.
3. No sight: there is no fog of war yet and combat does not ask who sees the target. A Ballista needs no scout, which WBC2 demands.

## Decided for Warlords

The owner took all of it on 2026-12-24; done in T272.

1. A cell of range is 1.4 m instead of 2 m for all who shoot.
2. Ballista 14 to 11, just under the Tower. Catapult and Mortar keep outranging it.
3. Nobody shoots at what his side does not see, even before the fog is drawn.
4. Damage of the Tower stays: a costly early attack is a principle of the game (owner, 2026-12-24).
5. Siegecraft keeps its 4 cells as in WBC2: a Ballista with it has 15 and outranges the Tower. That is what the research is for (owner, 2026-12-24).

## Open questions for Warlords

- How wide Age of Empires IV shows the map was not found, so screens were not compared with it.

## Sources

- [Age of Empires IV unit and building data (aoe4world)](https://data.aoe4world.com/)
- [Season nine update preview 12.0.1974 (Age of Empires)](https://ageofempires.com/news/age-of-empires-iv-season-nine-update-preview-12-0-1974)
- [Patch 13.1.4420 (Age of Empires)](https://www.ageofempires.com/news/age-of-empires-iv-patch-13-1-4420/)
- [Warcraft III human unit stats (mirror of Battle.net)](https://classic.hiveworkshop.com/war3/human/unitstats.shtml) and [building stats](https://classic.hiveworkshop.com/war3/human/buildingstats.shtml)
- Age of Empires II DE: our own extraction (T116). WBC2: `content/mechanics-map/combat.json`, `vision.json`.
