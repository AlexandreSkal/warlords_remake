---
id: T640
title: Slower arrows with less trail, and the RuneLord lifts and throws stones
status: review
implementer: claude
reviewer: claude
branch: claude/T640-runelord-stones
depends_on: [T611, T639]
area: [gameplay, art]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Effects/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, unreal/scripts/**, content/effects/**, content/mechanics/missile-flight.json, unreal/NOTES.md, reverse-engineering/notes/effects.md, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at "Arrows and bolts" at /game/effects
---

## Goal

Owner, 2026-12-29: the arrow a little slower, its trail less visible and less white; then the RuneLord, who throws stones in WBC2:
a fine effect of him lifting the stone from the ground and hurling it, "tipo a avatar".

## Context

- Arrows flew at 40 cells a second (WBC2). The speed is a rule: slower ones miss more often what walks. The owner asked for it.
- In the data of WBC2 his ordinary shot is a fireball (`Army.cfg`: `ADOX`, `F:EMF0`); the stones are his spell Doomstones
  (`reverse-engineering/notes/effects.md`). The wish of the owner goes first: his shot is a stone now.

## Requirements

1. Arrow at 28 cells a second; trail thinner, shorter, fainter and grey.
2. The shot of the RuneLord: a stone breaks out of the ground in front of him as he winds up, hangs there, flies and breaks on the target.
3. Doomstones and Stonecall get stones from the ground as well. None falls from the sky.
4. Damage, kind of damage, range, area and pace of the RuneLord stay as they were.

## Acceptance checks

- [x] `Warlords.Game.Effects.Stones` and `Warlords.Game.Combat.Spells`.
- [x] Films in the Hub.

## Implementer report

- `UWarStones` (`Effects/WarStones.h`), shape by `make_rocks.py`, material `M_FxStone`; missile kind `runestone` with the numbers of `fire`.
- His victims no longer burn, and the stone sounds like a throw and a rock, not like fire. The damage is still of fire in the rules.
- The Earth Elemental of Stonecall has no model: a plain cone stands where the stones meet.
- The tests were written after the code; none was seen failing first, but `Sound.Attack.Whose` did fail and showed that the stone was silent.

- 228 tests of `Warlords.Game` and the 403 of the Hub pass. The same 228 pass in the primary checkout
  after the merge, one run, peak 17.9 GB.
- **Left to run:** `Warlords.Game.Hud.Screen.Upgrade`. It asks for 22 GB and was refused three times (10.9, 21.9 and 21.9 GB could be
  taken), so it did not run with this change: `unreal/scripts/build_and_test.sh Warlords.Game.Hud.Screen.Upgrade`.
- Cost in a battle of 400: 0.01 ms a frame for the stones, 188 draws (187 before). The whole frame was not compared, the PC was busy.

- The owner refused the runes and the way of Doomstones on 2026-12-30: made anew in T656. The arrows still wait for a word.

## Review

No independent critic ran.
