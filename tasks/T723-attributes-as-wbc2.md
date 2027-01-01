---
id: T723
title: Hero skills and unit attributes act as in WBC2
status: review
implementer: claude       # the owner asked in chat, 2027-01-01
reviewer: codex
branch: claude/T723-attributes-as-wbc2
depends_on: [T721]
area: [gameplay, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Combat/**, content/mechanics/**, content/mechanics-map/**, hub/public/editable.js, hub/test/editable-content.test.js, tasks/T723-*]
validation: [unit]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: play a match with a hero; units far from him now fight better too, and the Undead recover only at night
---

## Goal

Owner, 2027-01-01: the mechanics work exactly as in WBC2 now. Here: hero skills and unit attributes in combat.

## What changed, with the evidence in Battlecry II.exe

- Recovery (0x512360, table 0x6198b0): all 100 rows. Health 9: 11 s for a hit, was 20; 14: 6, was 10; 19: 3.3, was 5; 30: 2, was 3.1.
  Undead: nothing by day, twice as fast at night. Trolls stay four times as fast.
- Morale (0x6165a0 to 0x6166cc): also outside the radius; all rows; half for the Undead. The radius is Command, at most 19 cells
  (0x5285b0), from middle to middle, and also out of a building. Command was never doubled. Who is in Fear, Terror, Awe or Chaos is not inside.
- Each living Knight Lord gives his hero 1 Morale (0x51d2c0).
- Race bonus (0x512a20, table 0x620bd8): by the race of the side, not of the unit. A Dark Dwarf hero gives 1 to engines and golems.
- Resistance (word 0x22 of the unit records) for every unit; in Chaos only its own (0x51d3b0). Golems are machines: no fear, poison or disease.
- Chaos and Awe in the order of the program (0x512a20, 0x5134c0): a bonus makes up for a disease; Awe does not halve researches.
- Training (0x619de8, 0x619c58, 0x619268) and Conversion (0x619a40) for every skill. WarEconomy.cpp is untouched.
- A table of a mechanic may have 200 rows, not 60 (`hub/public/editable.js`): a skill has 100, and there are 136 units.

## Differences that stay

- A dead hero: in WBC2 Morale and recovery read a pointer that only the destructor of the unit clears (0x510f87), so they go on until his
  body is gone; that this is the end of the death animation is inferred. Race bonus, Resistance and Merchant test his hits and stop at once
  (0x49a090, 0x49e470, 0x49e890). Ours stops all at once.
- Animals feel no fear in WBC2 (0x51dfe0); ours do. Found here, not built.
- Not built, as we do not have them: the researches for recovery and Resistance, the hero ability for recovery, heroes of an ally.
  There is no Dark Dwarf hero to play, so that bonus is tested by its rule only.
- A hero whose race is not in the table counts as one of his side's race (our choice).

## Implementer report

- Tests `Combat.Morale.{Table,Radius,Undead,KnightLords,Dread}`, `Combat.{Recovery,RaceBonus,OwnResistance,Golems,SkillTables}` failed
  on the old code; `Morale.Dread` failed partly because its wait was too short, since raised. `Combat.Rules.Armor` (armor 1 and 3 to 7)
  passed at once: coverage only. They were written in one batch, not slice by slice, because of the time of a build.
- Green, whole groups: Combat 48, Economy 16, Buildings 42, Hero 5, Weather 6, Orcs 24, Humans 6, Base 22, Record 4, Battle 12, Start 4,
  Voice 3; of the Hud only Cards, Hero, News, Panel, Words, Screen.Hero and Screen.HeroSheet.
- Computer: 33 of 34. `Computer.Match` reached its limit of 5,400 s once; then 12 of 12 runs alone ended (1,222 to 3,622 s). It did so
  before this task too (T718: 2 of 19, 1 of 9). In the failed run side 1 had one Ballista left and no one of side 2 had it as a foe.
- `node hub/server/schema/cli.js`: no errors. `hub/test/editable-content.test.js`: 12 of 12. Other Hub tests were not run.
- Not run: the other Hud tests, Campaign, Effects, Vision, Sound, Music and the blows of single units. No match looked at in a window.

## Review

(Reviewer and critic findings, decision.)
