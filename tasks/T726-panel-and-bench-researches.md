---
id: T726
title: Researches in the test bench, and the real values on the unit panel
status: review
implementer: claude
reviewer: codex
branch: claude/T726-panel-and-bench-researches
depends_on: [T720]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics-map/control.json]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: In "Army against army" press F7, choose researches for each side, and read the unit panel
---

## Goal

Owner (2027-01-01): the mechanics must work exactly as in WBC2. To see a research work, the bench must offer it and the panel must show it.

## Result: the bench

| What | Button | Key |
| --- | --- | --- |
| Researches in place of units in both lists | Researches: 3 of 20 | F7 |
| One of them, on the marked line | Learn / Known | = and - |
| All | All | Shift+= |
| None | None | Delete |

- A research brings those it asks for; taken away, it takes those that ask for it along.
- It counts at once, for the living too, also in the middle of a fight. Before the first order the armies also stand anew, because
  Training counts for new units only.
- Saved with the army, as `_known.armorer-1` in its text. Files of T720 load as before, without researches.
- "Take all away" and "Clear both armies" take units, not researches. Another race begins without.
- Offered: what `content/balance/buildings` has and what does not wait for its rules, also those without effect in a fight (Income).

## Result: the panel

WBC2 (program `0x4d58a0`, strings `0x62015c` "%d +%d" and `0x620164`; seen in play): the own value, a space, the bonus; "8 +5", "7 -2", "8".
Own: sheet and levels. Bonus, in one number: research, Morale, hero race, sky, Berserk, disease, fear; garrison and computer level of a tower.
Combat, Speed, Damage, Range, Armor and View of units and towers; Combat, Damage, Speed and Morale of the hero; the card that trains a unit.
Hits have no bonus. All come from `UWarCombat::Fighter` and `UWarSight::Of`.

Different from WBC2: Armor is one line, "P2 S2 C2 F2 M4 +1" (piercing, slashing, crushing, fire, magic), not a page of its own with the
percentage; View is in cells, as it is used, not the View number.

## Acceptance checks

- [x] `Battle.Bench.Researches`, `Hud.Research`: failed before, pass now. Research done in a building changes damage, range and armor on the
      panel of a living and of a new unit.
- [x] `Hud.Screen.Bench`: every new action by key and by what its button calls.
- [x] Pictures of the running game, with true clicks on the new buttons.

## Implementer report

Found, not changed here: a hero gains from "melee" and "all" researches (Weaponsmith: 23 +15). In WBC2 `0x51cdda` skips heroes for the
Damage and Range of researches, `0x512a20` and `0x5134c0` for Combat and Speed.

## Review
