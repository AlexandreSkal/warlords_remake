---
id: T720
title: Saved armies in the test bench, and a shorter start menu
status: review
implementer: claude
reviewer: claude
branch: claude/T720-bench-saved-armies
depends_on: []
area: [gameplay]
scope: [unreal/WarlordsSpike/**, unreal/scripts/ue/check_hud.py, content/test-layouts.json]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: In "Army against army", save two armies, put one against the other, clear and put others
---

## Goal

Owner (2026-12-31): in "Army against army" (4), save armies, put army X against army Y, clear all and put others together. Out of the
start menu: 6 (Normal rules, nobody attacks), 7 (500 against 500), 8 (Eight armies of 200), the Axe Woman and the Rune Elder.

## Result

The start menu has five layouts; those the owner saved follow from 6. `?Battle=`, `?Body=` and the same fields of a layout still work,
for scripts and `play_battle.sh`.

| What | Button | Key |
| --- | --- | --- |
| Save the army of a side | Save army, name in the box beside it (Enter saves too) | F5 |
| Put a saved army on a side | list under the civilization | F6, the next one each time |
| Drop a saved army | Forget; the units stay | Ctrl+F6 |
| Take both armies away | Clear both armies | Ctrl+Delete |

- F5 and F6 work on the side with the marked line (Page Up/Down); its buttons show the keys.
- What is saved is one army, not a pair: any of them can stand on either side. It holds civilization and units, not the formation.
- Without a name it gets one from its units, "Orcs: 10 Ogre, 10 Goblin". A written name that exists is saved over.
- A saved army and Clear go on the map at once, also in the middle of a fight. `*` after the name: changed since it was saved.
- Kept in `Saved/BenchArmies.json` of the checkout, not in git. A file that cannot be read is not written over.

## Verification

- New test `Battle.Bench.Saved`; `Hud.Screen.Bench` does each action by key and by button; `Start.Menu` counts the five layouts. Tests
  and code were written together, so no failing run came first.
- `play_match.sh --menu`: true clicks and keys save, clear and take armies; pictures looked at. Its clicks on the name box of the start
  menu had missed since the row of races came; they now go by name.
- No independent reviewer.
