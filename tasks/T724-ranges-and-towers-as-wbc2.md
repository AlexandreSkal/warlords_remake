---
id: T724
title: Shooting distance, towers and building fire as in WBC2
status: review
implementer: claude
reviewer: codex
branch: claude/T724-ranges-and-towers-as-wbc2
depends_on: []
area: [gameplay, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Computer/WarComputerLevel*, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Buildings/WarGarrison*, content/mechanics/**, content/balance/units/dragon.json, content/mechanics-map/**, reverse-engineering/notes/**]
validation: [unit, manual]
critics: [critic-gameplay]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Play a match and judge the shorter ranges and the breath of the Dragon at range 2.
---

## Goal

Who shoots, how far, how often and at whom is that of WBC2, except for the owner's decision of 2027-01-01: a cell of range is
1.4 m (30% less), while a cell of ground stays 2 m. The Dragon goes back to range 2.

## Requirements

1. One value, `range-cell-cm` in `content/mechanics/missile-flight.json`, for everything that belongs to a shot.
2. Buildings fire by `0x620ec8` and hit by `0x620eec`; the level of a computer adds to their Combat, not to their damage.
3. At a building neither its Speed nor point blank counts.
4. Nobody shoots at what his side does not see, player or computer.
5. The Gobshooter has no least range. A tower of 30 does 36 to a Dwarf Infantry.
6. High ground stays as it is.

## Implementer report

Reach from edge to edge; of a tower from its middle to the edge of the target.

| Shooter | Before | After |
|---|---|---|
| Tower, empty (12) | 24 m | 16.8 m |
| Crossbow (10) | 22 m | 15.4 m |
| Ballista, Catapult (14) | 30 m | 21 m |
| Gobshooter (14) | 30 m, not under 12 m | 21 m, no least |
| Bone Catapult, Scorpion, Kobold Sniper (12) | 26 m | 18.2 m |
| Runelord, Titan, Red Mage, Longbow (8) | 18 m | 12.6 m |
| Squire, Troll, Shaman, White and Black Mage (6) | 14 m | 9.8 m |
| Barbarian (4) | 10 m | 7 m |
| Dragon (4, now 2) | 10 m | 4.2 m |
| Least range, Ballista and Catapult | 12 m (16 from range 15) | 8.4 m (11.2) |

Follow the cell of range: reach, least range, +1 of high ground and walls, research, garrison, strays, point blank, how far a bolt flies.
Stay on the ground: splash, breath, dread and explosions (they are about bodies around a place, not about reach), the speed
of missiles (tuned against walking), 32 m of charge, 6 m a siege engine falls back, 24 m of a post, where a computer starts (54 m).

Found on the way and fixed:
- A bolt flew its range from the muzzle, so a Ballista at its full reach never hit.
- The first shot of a building waited half a cycle; in WBC2 it leaves at once. Then 3.000 s at Speed 1 and 2.400 s at Speed 2, measured in play.
- Infantry inside the tower of a computer adds 1 Combat more (`0x520520`).

Differences that stay:
- WBC2 asks a human side for sight and not a computer; ours asks both, as told for this task.
- A tower that loses its target and gets another in the middle of a cycle waits for the rest of it; WBC2 forgets the wait
  when nobody was left in reach. Its shots leave on a tick of 1 s, ours do not.

Tests: the first version was written whole and seen to fail before the code, in one build and not slice by slice. The first shot
and the bolt at full reach were seen to fail on their own. On the final code, no failures in: Combat,
Battle, Buildings, Computer, Effects, Orcs, Humans, Troll, Gobshooter, Vision, Campaign, Base, Record, Economy, Hero, Start,
Sound, Voice, Music, Weather, the other unit tests (Giant to Barbarians), RTSUnits, Hud.Cards, Panel, Routes, Stances, Groups,
Words and every Hud.Screen but the Upgrade tests. Before the last two fixes only: Hud.Cells, Grid, Hero, Map, News, Next.
Not run: Hud.Screen *Upgrade (27 GB), the other RTS tests, Hub.

Dragon: filmed by the rules (`film_effects.sh <out> dragon`). It hangs off the edge of the group, the jet goes from the mouth down to
the first rank and the clip is whole. Not filmed: a target right under it.

## Review
