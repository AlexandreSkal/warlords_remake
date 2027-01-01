---
id: T732
title: The retinue of the hero, as in WBC2
status: review
implementer: claude
reviewer: codex
branch: claude/T732-retinue
depends_on: [T728, T729, T730]
area: [gameplay]
scope: [unreal/WarlordsSpike/Source/**, content/mechanics/retinue.json, content/mechanics/setup-points.json, content/mechanics-map/**]
validation: [unit]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: At the end of a match press 8 and choose who joins; before the next one give points (Right), press P and call them with Q to I
---

## Goal

Owner (2027-01-01): the mechanics must work exactly as in WBC2. Units that learned in a match can stay with the hero and come to the next.

## What WBC2 does

Program `Battlecry II.exe`, read from the machine code. Values: `content/mechanics/retinue.json`, with the addresses in its notes.

| Question | Answer | Proof |
| --- | --- | --- |
| When | At the end, after victory, defeat and resignation alike; only for the player | `0x43c1d0`, from `0x418020` |
| Who | Two medals (our level 3) and Combat 8 or more; no machine or golem, Eye of Oros or dragon | `0x43c1d0`, `0x510e34` |
| Generals and allies at any level | The manual (pp. 25, 31) says so, the program does not | `0x43c1d0` |
| How many are offered | Eight. Of more the one with least 5 x medals + Combat goes, when a new one has more by 3 x medals + Combat | `0x43c1d0` |
| A stranger | After five minutes, when no general can be kept: one of ten by chance for each race, without medals | `0x61b6f0` |
| Places | By Command: 1 at 0, 4 at 10, 8 from 20 | `0x6191e0` |
| Price | Set-up points of the unit, 1 more from level 5, 2 more at level 8 | `0x441700`, `0x61b8d0` |
| What is kept | Level, experience, name, battles; not what hero and research gave | `0x43c1d0` |
| The fallen | Lost; the graveyard keeps eleven with their killer, the best first | `0x517a70` |
| Not brought | Safe at home | `0x43c1d0` |
| Army limit | Nothing, and so for every unit of the set-up, also basic ones and those of the computer | `0x51d140`, flag `+0x1af` |
| Training | Only who has no experience gets it | `0x43cfc0` |
| Computer | Has no retinue | `0x442570` |

T729 said that units of the set-up count for the army. That was wrong and is corrected here.

## Result

| What | Button | Key |
| --- | --- | --- |
| The page, and back | Retinue, on the end screen | 8 |
| A recruit joins; without a free place he waits for one | his button | A to K |
| The member leaves for the waiting recruit, or is sent away | his button | Q to I |
| Before a match: a member comes or stays at home | At home, Comes | P, then Q to I |
| None | None | Delete |

- Saved with the hero (`FWarHero::Retinue`). A hero saved before has none.
- Members are called anew for each match; "Play again" calls the same ones, if they live (`?SetupRetinue=1.3`, by `FWarVeteran::Id`).
- With fewer points the retinue is paid first: the last called stays at home, then the army is cut.

## Ours, for the owner

1. Members above the places stay. WBC2 throws them out when the page opens.
2. A stranger without a model in our game is drawn again among the others of his list.
3. Buttons instead of dragging: a recruit, then the member he replaces. Names cannot be typed over.
4. The graveyard is only a line on the page, whom this match took or the best of all.
5. The battle where somebody fell is not written on the grave.
6. In a test layout the saved hero stays out, and his retinue with him. Until now every race but the Dwarves is such a layout.
7. Who leaves the game without resigning changes nothing: the fallen of that match live.
8. Not done: units won in the campaign, followers bought from merchants, the four units a hero unlocks.

## Acceptance checks

- [x] `Retinue.*`, `Setup.Retinue`, `Setup.Give`, `Setup.Menu`: expected values are those of the program.
- [x] `Hud.Screen.Retinue`: every action by key and by what its button calls.
- [ ] Seen on the running game: nobody has looked at the two pages yet.

## Implementer report

Tests on the branch, all pass: Retinue 5, Setup 7, Hero 14, Start 4, Record 4, Campaign 5, Hud 53, Computer 37, Combat 49, Buildings 42,
Economy 17, Magic 12, Battle 13, Base 22, Humans 9, Orcs 24, Research 4. Not run: Effects, Giant, Troll, Vision, Voice, Sound, Music, Weather
and the groups of single units. `node hub/server/schema/cli.js` has nothing against the new file; the tests of the Hub were not run.

Seen to fail first, with stubs: `Setup.Give` (army limit), `Setup.Retinue`, `Setup.Menu`, `Hud.Screen.Retinue` (at its first check) and, for
the numbers of the members, `Retinue.Choose`. The first run of the `Retinue` group crashed in `.Choose`, so its other four were not each
seen to fail. Three expectations of the tests were wrong at first and were corrected: a Dwarf has three professions to choose from, not
four; with fewer points the army keeps what the retinue leaves; a rare name needed more rolls.

Not tested: a real match from menu to menu in the running game, the look of the two pages (the tests draw nothing), a save file written by
an older build (the test saves a hero without a retinue with this build), and matches of the computer with set-up points, which has more
room in its army now.

Unknown: whether a bought unit that an enemy converts takes army points of its new side in WBC2. Here it takes none.

The end of a campaign battle offers recruits too, to the hero of that race. But campaign battles have no set-up points, and the start menu
plays only the Dwarves with the saved hero, so members of a Human or Orc hero cannot be called yet.

## Review

Review with T731 (2027-01-01, `game-critic`), fixed with tests: Dark Dwarves, Barbarians, Daemons and Fey would have played the saved hero of another
race (now `UWarHeroes::SlotOf`); a full list of recruits says why nobody can go. Since the merge every race plays its saved hero from the menu.
Seen in a hidden window, as Humans: a unit joins at the end, is called with points and stands beside the hero in the next match.
