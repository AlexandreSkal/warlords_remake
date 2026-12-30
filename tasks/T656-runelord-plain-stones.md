---
id: T656
title: The RuneLord throws plain stones, and Doomstones is a volley at one target
status: done
implementer: claude
reviewer: claude
branch: claude/T656-runelord-plain-stones
depends_on: [T640]
area: [gameplay, art]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/ue/**, content/effects/**, content/mechanics/spellcaster.json, content/mechanics-map/magic.json, unreal/NOTES.md, reverse-engineering/notes/effects.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-30, about T640: the runes on the stone were unnecessary, a plain stone is good. In the spell the stones are to be conjured
at the RuneLord and fly from him to the target. With two enemies one behind the other and two stones, both stones strike the one in
front and none the one behind, unless the first stone kills him: "algo mais natural e realista".

## Requirements

1. No rune, no glow, no sparks on any stone.
2. Doomstones: six stones rise round him and fly one by one at the nearest enemy within 8 cells, units before buildings. Each strikes the
   first enemy on its way, 50 crushing damage before armor. When the target falls, the stones still in hand go to the next.
3. Without an enemy within reach he does not cast and keeps his mana. When he dies, the stones fall.

## Acceptance checks

- [x] `Warlords.Game.Combat.Spells`, seen failing first in all its new points.
- [x] Films `runelord`, `doomstones`, `stonecall`.

## Implementer report

- A change of rule: before, as in WBC2, every enemy within 8 cells took 50 at once. Now it is up to 300 on one, or spread over those who
  fall. The number of stones (6) is mine, for the owner to balance: `unit-spells` in `content/mechanics/spellcaster.json`;
  `volley-rise` and `volley-gap` there are the seconds.
- Stones already in the air when the target falls fly on past him and may miss the one behind: they come from both sides of the RuneLord.
- He still casts by himself with 3 enemies within 6 cells, or any when he is weak, as in WBC2.

- After the merge 235 of 236 tests of `Warlords.Game` pass in the primary checkout, and the 414 of the Hub.
- **Left to run:** `Warlords.Game.Hud.Screen.Upgrade`: it asks for 22 GB and was refused (15.5 to 19.6 GB could be taken).

## Review

No independent critic ran.

Approved by the owner on 2026-12-30 ("aprovado"); the six stones stay.
