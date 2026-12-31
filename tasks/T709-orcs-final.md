---
id: T709
title: "Orcs: the last look in the game"
status: review
implementer: claude
reviewer: claude (subagent art-reviewer, for base and army)
branch: claude/T709-orcs-final
depends_on: [T665, T666, T667, T668, T669, T670, T675, T678, T684, T685, T689, T690, T691, T692, T693]
area: [gameplay, art, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Tests/WarOrcsTest.cpp, unreal/scripts/ue/import_voices.py, unreal/NOTES.md, content/ui/pictures/**, content/art/orcs/**, content/art/unreal-units.json, art/models/orcs/ogre/**, art/concepts/ui/card-style/**, tasks/T709-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 2
needs_owner_approval: true
waiting_on: owner
owner_action: "Play ?Race=orcs and look at the Ogre (rig/body v005, model/assembled v007), the card of the Giant Bat (v002) and the Orchold; decide the list below"
---

## Goal

Part `final` of "Do the whole race" (owner, Hub, 2026-12-30): play `?Race=orcs`, see that everything is there by button and by key with its own art,
voice, card and effects, run the audit and `validate`, mend what is small, and show a base and an army to the reviewer. What is large is listed only.

## Acceptance checks

- [x] A button and a key end in the building, unit, research and level itself: `Orcs.Whole`.
- [x] Each building and unit has its card, model, voice and sound of a blow: `Orcs.Looks`, seen failing first. Only the Basilisk has no model.
- [x] Audit (48 units, nothing out of the standard) and `art-cli.js validate` (123 units) without problems.
- [x] Base and army seen by `art-reviewer`: passed at the second try.

## Mended

- Nine units spoke in no race: Harpy, Dragon, Eagle, Griffon, Firebat, Daemon, Battering Ram, Catapult, Titan of the Dwarves. Their voices lay
  under the code of WBC2; `import_voices.py` now files them under the id of the balance.
- No card: Eyrie, Rampart and its gate (the picture the other races have), Giant Bat (picture of its 3D model).
- Ogre: the game dyed his skin with the colour of the side. Darker violet slate, club brown: `art/models/orcs/ogre/light/skin.py`, `rig/body` v005,
  `model/assembled` v007, both in review.

## Large, not made: for the owner

1. Basilisk (T670, blocked): no light model approved, so no model and no effect in the game; a plain figure stands in.
2. Orchold (T667): in the game with five levels, waits for the owner; no independent reviewer saw it alone.
3. Painted cards of the Giant Bat, Harpy, Rampart and Rampart Gate, plain 3D pictures now. Quota of the generators was used up on 2026-12-30;
   the rows of the Giant Bat in `art/concepts/ui/card-style/` are ready.
4. The computer does not play the Orcs, and Trolls throw no sheep (T666).
5. Large bodies stand in each other in melee (T708).
6. The pure blue of the band on Orc Tower and Totem is louder than anything in the base; raised on purpose, because red was lost on red clay.

## Films

`~/Projects/warlords-media/orcs/t709/`: base, pages of the buildings, army, a blue and a red Ogre, `fight.mp4`, and the steps that make them.

## Review

`art-reviewer`, a new one for each result.

| Result | First | Second |
|---|---|---|
| Race, base and army | refused: gate across the wall (fault of the film, not of the game), skin of the Ogre dyed | passed |
| Card of the Giant Bat | v001 refused: wings edge-on, dark at 60 pixels | v002 passed |
| Ogre | v005 as above | `rig/body` v004, `model/assembled` v006 refused: club grey. Mended in v005 and v007, which nobody reviewed: the owner decides |

Nothing was approved in the place of the owner: the permission of the run is not open for the Ogre nor for the Giant Bat.
Remarks left: card of the bat a little better at `at` 0.15, `up` 45, `turn` 310; Orc and Goblin hang their heads in Idle; moving units look
smeared in the film, to be seen once in a live match.

## Checks

- `Warlords.Game.Orcs` (24) and `Warlords.Game.Hud` without `Hud.Screen.Upgrade` (44) pass in the worktree. Hub: all pass.
- Played with true clicks and keys, `?Race=orcs`: every building placed, Orchold to level 5, Eyrie to 3, gate in the wall, seven pages of cards.
- In the primary after the merge: Ogre and voices imported; Orcs, Ogre, Voice and RTSUnits (36) pass.
- `Hud.Screen.Upgrade` passes in the primary (18.2 GB at the peak), after 5.8 GB of old scratch files left `/tmp`, which lives in memory. `Hud.Screen.OrcholdUpgrade` and `EyrieUpgrade` passed too.
- No person heard the voices.
