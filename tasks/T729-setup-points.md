---
id: T729
title: Set-up points, units bought before a match as in WBC2
status: review
implementer: claude
reviewer: codex
branch: claude/T729-setup-points
depends_on: [T723]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/scripts/play_matches.sh, content/mechanics/setup-points.json, content/mechanics-map/**]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: In the start menu press Right for points and P for the units, start a match
---

## Goal

Owner (2027-01-01): the mechanics must work exactly as in WBC2. Each side has 0 to 50 points and spends them on units that stand beside
its hero when the match begins, on top of hero, builder, resources, towers and mines.

## What WBC2 does

Program `Battlecry II.exe`; `0x442570` read from the machine code, for it is not among the decompiled functions.

| Question | Answer | Proof |
| --- | --- | --- |
| Which units | Up to seven basic units of the race, in a fixed order; any number of each | `0x441740`, `0x4407a0` |
| Price | In the unit record; the same as `setupPoints` on our sheets | `0x67da0a`, sheets compared |
| More | The retinue, a little dearer by level; four special units a hero unlocked | `0x441700`, `0x4423f0` |
| Amount | One number for all sides, 0 until chosen; 50 in Pitched Battle, 5 in I Am The Greatest | `0x4dbaf0`, `0x4d6260`, `0x4e0fa0` |
| 50 at most | The screen takes up to 80, with what the hero's items or race add | manual p. 11; `0x43d8d0` |
| Points left over | Nothing: only that screen reads them | references to `0x9b12a4`, `0x9b12a8` |
| Training | Basic units get the hero's Training, as any new unit | `0x49abc0` |
| Army limit | Not asked when they are made; they are units like all others | `0x43cfc0`, `0x49abc0` |
| Place | Near the start, 4 or 5 cells to each side by chance, the nearest free place | `0x43cef0`, `0x434d90` |
| Computer | Its builder first, then a group for 8 points at a time and one for the rest, each one of four by chance; at most 50 units; the Squire spends half | `0x442570`, table `0x61b8e8` |

That level 1 in the side record is the Squire follows from the offered level 2, Knight (`0x48a4e0`), and the Merchant table `0x60e530`.

## Result

| What | Button | Key |
| --- | --- | --- |
| Amount, 5 at a time | -5, +5 in the start menu and on the page | Left, Right |
| Amount, 1 at a time | -1, +1 on the page | - and = |
| Page with the units | Set-up points | P; back with Esc or P |
| One unit more, one less | +1, -1 on its row | 1 to 7, with Shift one less |
| None | None | Delete |
| Start | Start | Enter |

- Kept for the next match: the amount, and an army for each race. Fewer points send home what they no longer pay, the last bought first.
- As options of the map: `?Setup=20?SetupArmy=dwarves_runelord.1`. `SETUP=20 unreal/scripts/play_matches.sh` gives both computers points.
- The record of a match has `setup` on each side that had points.
- `WarSetup::PutAround` places any list of units beside a place: clear of all bodies, on ground one can walk to. For the retinue later.

## Ours, for the owner

1. Places: a spiral from 3 m around the hero, the first bought nearest, instead of chance.
2. Dwarf Lord and the mages are not for sale to a player in WBC2, while the computer may get them. Owner, 2027-01-01: as in WBC2, so it stays.
3. The points count in every layout with bases, also the tests; a battle of the campaign has none.
4. Not yet: retinue, unlocked units, points from items and race bonuses (`0x6d3f4c`), handicapping, Pitched Battle.
5. Owner, 2027-01-01: the computer attacks only once its first Citadel stands. What WBC2's computer does was not looked up. It attacks as
   before when that Citadel fell, or when it cannot get one: nobody to build it, no room, or no price and no mine that pays it.
6. Owner, 2027-01-01: besides that, no first attack before 120 s of the match, also when it cannot get a Citadel: `first-attack-seconds` in
   `content/mechanics/computer-player.json`. It leaves at its next look, which comes every 15 s.

## Acceptance checks

- [x] `Setup.Shop`, `.Computer`, `.Places`, `.Ground`, `.Give`, `.Menu`: expected values are the lists, prices and groups of the program.
- [x] `Hud.Screen.Setup`: every action by key and by what its button calls.
- [x] True clicks on the buttons in the running game, with pictures of menu, page and start.
- [x] `Computer.BaseFirst`: no attack before the first Citadel, unless it cannot get one.
- [x] `Computer.FirstAttack`: no attack in the first 120 s, with a Citadel and with nobody to build one.
- [x] Matches of the computer against itself, with and without points.

## Implementer report

Tests, on the branch: `Setup` and `Start` pass, twice; `Hud` 49 and `Computer` 35 pass; the filter of Setup, Start, Record, Hero, Campaign,
Battle.Bench, Catalog and Match 28 pass. Not run: the other groups (Combat, Buildings, Economy and so on).

Test first only in part: with stubs the run of `Setup` crashed in `.Computer`, so the others were not each seen to fail. `.Ground` and
`Hud.Screen.Setup` came with or after the code and were never seen to fail.

Matches, Knight against Knight, dwarves, all ended with a winner:

| Map | Points | Seed | Seconds | Winner | First attack |
| --- | --- | --- | --- | --- | --- |
| L_Match | 50 | 1 | 1783 | 2 | both at 15 s, 14 and 12 soldiers |
| L_Match | 50 | 2 | 1254 | 2 | both at 15 s, 15 and 13 soldiers |
| L_Westeros | 20 | 1 | 991 | 1 | side 1 at 15 s, 8 soldiers |
| L_Match | 0 | 1 | 1116 | 2 | not in the first minute |

These matches say that it runs, nothing about balance.

### The first attack waits for the Citadel

Cause: 12 to 15 bought soldiers are simply enough for a first wave (6 for a Knight, 10 without a level). The full army (`bFull`), suspected
before, was true in some cases but not needed: in the failing test it was false in three of eight attacks, and they left all the same.

`Computer.BaseFirst` was seen to fail first, in the four checks where it must wait; the checks where it must still attack, defend and convert
passed before and after, as they should. Groups after the change, all pass: Setup 6, Computer 36, Start 4, Combat 49, Buildings 42, Economy 17.

Same seeds, Knight against Knight; the Citadel stands at 43 to 48 s:

| Map | Points | Seed | First attack before | First attack now | Ends at, now |
| --- | --- | --- | --- | --- | --- |
| L_Match | 50 | 1 | 15 and 15 s | 60 and 61 s | 1113 s |
| L_Match | 50 | 2 | 15 and 15 s | 60 and 62 s | 552 s |
| L_Westeros | 20 | 1 | 15 and 180 s | 60 and 241 s | 997 s |
| L_Match | 0 | 1 | 255 and 241 s | 255 and 241 s | 1037 s, again 1567 s |
| L_Match | 0 | 2 | not played | 255 and 241 s | 943 s |

The same seed does not play the same match twice, even on one build (last but one row), so lengths and winners cannot be compared.

### And for two minutes

Measured before the change, 0 points, to see whether anybody attacked earlier than 120 s: nobody. First attacks of Squires (L_Match and
L_Westeros, two seeds each) from 255 s, Knights 241 s, Lord and Prince 331 s, without a level 361 s; Warlord and Emperor not within 420 s.
The layouts without an opponent have no computer side; "Defend a free base" has a Knight by the normal rules (read, not played).

`Computer.FirstAttack` was seen to fail first: it left at 15 s in both cases. `Computer.Patience`, `.CallBack`, `.Level.Attack` and `.BaseFirst`
now begin after the two minutes, for they test the other reasons to attack. After the change all pass: Computer 37, Setup 6, Start 4, Hud 49.
Combat, Buildings and Economy were not run again after this last change.

50 points, L_Match, Knight against Knight: first attacks at 120 and 122 s with seeds 1 and 2; the matches ended with a winner at 625 and 1689 s.

## Review
