---
id: T710
title: A test bench where the owner puts two armies together and orders both
status: done
implementer: claude
reviewer: claude
branch: claude/T710-army-test-bench
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/**, content/test-layouts.json]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-31): choose the civilization of both sides, how many of each unit each has (10 Ogres, 10 Goblins), order the enemy to
attack, on any map, the flat one above all. To look at combat and movement while the Orcs and the Dwarves are worked over again and
become the standard for the next civilizations.

## Result

"Army against army" in the start menu (4), M changes the map. On the map a panel has the orders (always there) and the armies (F1).

| What | Button | Key |
| --- | --- | --- |
| Civilization of a side | list above its units | Page Up/Down to the race, then - and = |
| More or fewer of a unit | -10 -1 +1 +10 | Page Up/Down, - and =, Shift for ten |
| Take all away | under the units | Delete |
| Attack, enemy / you / both | Attack | F2 / F3 / F4 |
| Stop | Stop | Ctrl with the same |
| Back to where they began | Back | Shift with the same |
| Same fight again | Place again | Backspace |
| Around the middle of the view | Place where I look | Shift+Backspace |
| 20, 40, 60 or 80 m apart | n m apart | End |
| Command the enemy unit by unit, and back | You command | Insert |
| Speed, 0.5 to 2 | 0.5 ... 2 | Home |

- They stand in the formation of the game and wait. An attack is the order a player gives a group; who then stands about goes for the nearest
  enemy. At 20 m they see each other (24 m) and fight without an order.
- A change shows at once while nobody was sent; after that it waits for Place again.
- No bases, computer, victory, fog or record of the match. 300 units a side at most. The last armies are kept for the next time.
- For scripts: `?Bench=1?Army1=dwarves_dwarf-infantry.10?Army2=orcs_ogre.10_goblin.10`.

## Verification

- New tests `Battle.Bench.Armies`, `Battle.Bench.Orders`, `Hud.Screen.Bench` (each action by key and by button); `Start.Menu` extended.
  Tests and code were written together, so no failing run came first.
- `play_match.sh --steps` on L_Field, L_Match, L_Westeros and L_Terrains: placed, sent and fought, pictures looked at.
- Primary checkout after the merge: all of Warlords.Game and Warlords.RTSUnits in three runs, 293 passed, none failed.
- Copying `Intermediate/` into a worktree makes the build go to the primary checkout; leave it out.
- No independent reviewer.

## Later

T701, T705, T706 and T708 came to `main` on 2026-12-31 (owner, chat): the bench shows that combat. Open there: rear ranks that stand
still, see `content/playtests/2026-12-30-combat-lab.md`.
