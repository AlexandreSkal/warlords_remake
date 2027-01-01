---
id: T728
title: Every class of WBC2 for the playable heroes, and abilities and single skills bought with ability points
status: review
implementer: claude
reviewer: codex
branch: claude/T728-hero-classes-and-abilities
depends_on: [T723, T725, T726]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics/hero-abilities.json, content/mechanics/hero-levels.json, content/mechanics-map/**]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Finish a match with a hero of level 4 or more and buy an ability and a skill on the end screen
---

## Goal

Owner (2027-01-01): the mechanics must work exactly as in WBC2. The hero of the Dwarves, Humans and Orcs chooses among all classes his
race has there, and his ability points buy abilities and single skills, not only attributes.

## Result: classes

Humans 18, Orcs 4 (Fighter, Thief, Assassin, Shaman), Dwarves 3 as before. Attribute, armor, limits and prices are those of the program
(`0x61b198`, `0x621ad0`, `0x621b70`). In `content/mechanics/hero-levels.json` a class now names all its races. The casting a class adds waits
for magic. Heroes of the computer are as before.

## Result: the end screen

| What | Keys | Price |
| --- | --- | --- |
| Profession, then class | 1 to 7 | |
| Attributes | 1 to 4 | as before |
| Single skills | Q to P | 1, then 2, 3 and so on, up to 99 (program `0x542e90`, `0x540740`) |
| Abilities: 3 of his race, 4 of his class | A to J | 3 to 20 |

- Kept in the saved hero (`FWarHero::Abilities`, added to what was there: a save from before loads, tried with a copy of the owner's).
- What waits for a system is shown dim with its reason and is not sold. So is Magery, which nothing uses yet.
- The sheet of the hero (I) names what he has.

## Result: abilities

`content/mechanics/hero-abilities.json`: 83 abilities in 85 places. 43 are sold and work; 40 wait: 38 for magic, Forest Lord for the High
Elves (Unicorns), Treemaster for the Wood Elves (Treants).

| Works | How many |
| --- | --- |
| Skills | 17 |
| Damage, armor, immunity, sight | 9 |
| Prices and training times | 6 |
| Income, trade, recovery of the side | 4 |
| His blows: kill outright, heal him, three times against the Undead | 7 |

Firestarter is in the second row and also sets alight; the rows count what each does first.

Decided from the program: what an ability adds to skills (`0x543aa0`), damage, armor and sight (`0x434e10`) is his own value, not the "+n"
of the panel (T726). What it does for the side ends when he dies.

Where the text of WBC2 and its program differ, the program counts: Backstab costs 10, Wealth gives 2 of each resource, Hordemaster leaves
out Shamans and Giants, half and half leave 40%.

## Acceptance checks

- [x] `Hero.Classes`, `Hero.Abilities.*`, `Economy.Trade.Ability`, `Hud.Screen.HeroAbilities`: each failed first, pass now.
- [x] `Hero.Abilities.All`: every ability on sale changes what a minute of a match shows, for each class of the three races; with the effect
      taken out of the file it fails (tried with three).
- [x] Every ability of every class by its key and by its button.
- [x] Pictures of the running game: end screen of a Dwarf and a Human, hero sheet.

## Implementer report

Not done, known: the "school of magic" in the text of Magic Academy was not found in the program, so it gives only its 10 Training.
A hero can never hold 8 abilities, as 7 are offered. The heroes of the computer buy none; in WBC2 they get the one of their race from level 5.

For T730: an ability or skill is sold when its "Waits for" is taken away; its `Stat` rows (casting, first-spell, mastery, mana-time,
healing, combat and speed of Daemons) are in the file and read by `FWarHero::Gift`.

## Review
