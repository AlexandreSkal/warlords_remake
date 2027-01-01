---
id: T722
title: Tell the sides apart in a large battle
status: review
implementer: claude
reviewer: claude
branch: claude/T722-team-colour-reading
depends_on: []
area: [art, gameplay]
scope: [unreal/WarlordsSpike/Source/**, unreal/scripts/ue/**, content/mechanics/team-marks.json, content/mechanics-map/combat.json]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Look at a large fight in "Army against army" and say whether the patches on the ground are too strong or too weak
---

## Goal

Owner (2027-01-01): the colours of the units are too subtle, in a larger battle the troops are hard to tell apart. Not very colourful
units, but a better way to see whose is what. Try the selection in the colour of the player too, and see if dark blue reads badly.

## What was tried

Same fight, nearly frozen, one picture for each: Dwarves against Dwarves, Humans against Orcs.

| Tried | Seen |
| --- | --- |
| Lighter cloth, 1.9 to 4 times | 1.9 is enough for Dwarves. Orcs, Goblins and Knights show little cloth, so it does not help them |
| Rim in the colour | Faint helps a little, strong looks like plastic |
| Thin line on the ground under all | Hidden by the crowd, and looks like a selection |
| Soft patch on the ground | The best: shows the line of contact for every race. 60% too colourful |
| Ring in the plain blue | Lost in the shade, as the owner feared |
| Ring in a lighter blue, dark edges, pale middle | Reads on mud, grass and shade |

## Result

- Cloth of all eight sides 1.9 times as light and a quarter more saturated (`WarSide.cpp`), rim of 8%.
- Patch of 28% under every unit the player sees (`content/mechanics/team-marks.json`, 0 takes it away). None for units in the fog, the dead,
  buildings and neutrals.
- Selection ring in the colour of the side. An enemy selected to see his values has a ring in his colour.

## Verification

- New test `Vision.TeamMarks` (own, enemy, fog, selected, dead); `RTSSelection.Rings` extended. Tests and code were written together, so no
  failing run came first.
- 300 against 300: 7.5 to 10.9 ms a frame, before 8.7 to 12.7; no cost that shows over the noise.
- Before and after: `unreal/captures/t722-before.jpg`, `t722-after.jpg`.
- Not looked at: the other six colours, snow and sand, fliers. No independent reviewer.
