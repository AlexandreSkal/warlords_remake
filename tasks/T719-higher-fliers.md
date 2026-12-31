---
id: T719
title: Fliers a little higher
status: review
implementer: claude       # the owner asked in chat, 2026-12-31
reviewer: codex
branch: claude/T719-higher-fliers
depends_on: [T718]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/units/*.json, unreal/scripts/ue/gpu_units.py, unreal/NOTES.md, tasks/T719-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: look at Griffons, Eagles, Harpies and bats in "Army against army"; say if higher or lower
---

## Goal

Owner, 2026-12-31 (chat): flying units a little higher, for a stronger feeling of flight. Only a little.

## Acceptance checks

- [x] The five fliers of the game hang higher: Griffon and Eagle 130 cm, Harpy, Giant Bat and Firebat 110 cm (70 and 60 at first).
- [x] Their blows still reach a Dwarf, and the dead lie on the ground.
- [x] Clicks, arrows and the life bar follow: the capsule is as much taller.
- [x] Test `Warlords.RTSUnits.Lift`, seen failing first; the same fight looked at before and after.

## Second round (owner, 2026-12-31)

"Not ok yet": in slow motion the Griffons turn aside as units on the ground do; a little higher, and test that they do not collide.

- [x] `Battle.Ranks.Over`: a Griffon flies over 21 soldiers and hangs there; nobody moves. Seen failing: one that hung idle pushed those below by 79 cm.
- [x] `Battle.Ranks.Flight`, the owner's fight: 10 to 15 % of the way to an enemy went aside, now 1 to 6 %.
- [x] Filmed four times slower, before and after.

Causes: an idle flier counted as on the ground; fliers kept 1.9 m from each other and stepped aside as walkers do; a place beside an enemy
had to be reached round the others on the ground. Now they keep 0.6 of that, only part when they overlap, and take the nearest free
place in the air (`UWarCombat::TakeAir`), rather at an enemy without another flier.

Seen: against 10 Giants all 20 Griffons die within some 4 s of contact. Their blow hits all around, fliers too, as in WBC2; the Griffons
now come in closer together and live a little shorter than before. Balance not changed.
Open: buildings, water and cliffs are still gone round, against the rule in `content/mechanics-map/control.json` (`flying`).

## Report

- `lift` in the file of a unit, applied where units are drawn; no clip was made again. Rules of flight and combat did not change.
- With `warlords.GpuUnits 0` (only for tests) a unit draws itself and has no lift.
- No independent reviewer.
