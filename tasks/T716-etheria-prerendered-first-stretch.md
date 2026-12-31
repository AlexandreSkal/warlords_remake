---
id: T716
title: Campaign map of Etheria as a pre-rendered 3D world, first stretch
status: in-progress
implementer: claude      # session opened by the owner, 2026-12-31
reviewer: claude
branch: claude/T716-etheria-prerendered-first-stretch
depends_on: [T618, T628, T659]
area: [art, gameplay, map]
scope: [art/models/world/etheria/**, unreal/WarlordsSpike/Source/WarlordsSpike/Game/**, unreal/scripts/**, unreal/NOTES.md, content/world/etheria/**, tasks/T716-*, tasks/T631-*, PROGRESS.md, AGENTS.md]
validation: [unit, manual]
critics: [critic-ui]
max_attempts: 3
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-31: the map feels small and cramped on its sheet. He wants the experience of the endgame Atlas of Path of Exile 2: mountains and
forests that really look like it, a much larger zoom out where the castles get small, and the need to travel over the map.

This task is the first stretch: Siria, Barad-Dumyr, Kor and what lies round them (about 10 provinces). The owner approves it by playing. Then the
whole continent, the switch to it, and the picture of the Hub, in tasks of their own.

## Decisions of the owner (2026-12-31)

1. **3D rendered beforehand, in tiles**: the world is made heavy in Blender and photographed at several zooms. The game loads only the tiles on the
   screen. One slope of the camera at every zoom, no turning. As realistic as possible.
2. T631 v005 is the guide of the colours, not the map itself.
3. No sheet, no table, no candles: sea and clouds at the edges.
4. The same continent, 117 provinces, neighbours and rules.
5. The world is 8 to 10 screens wide at the normal zoom. It opens at the capital of the player with 3 to 5 provinces on the screen. Drag, keys and a
   button "back to the capital". No fog and no travelling hero yet.
6. Castles never vanish: they shrink to a least size, with a light and the banner of their race over them.
7. Mountains higher than castles, closed forests, dramatic light, colours a little pushed by realm.
8. Borders: near, only the province pointed at and those that can be attacked; far, only those between realms, with the names of the realms.
9. The 105 ordinary provinces get a small landmark each (8 to 10 models, repeated) with the banner of the holder.
10. Castles of Humans, Orcs and Dwarves are the models of the game; High Elves from Blender; the other races keep the present figure.
11. Motion: sea, shadows of clouds, snow in the north, smoke and lava at the Daemons. No day and night.
12. The present map stays in the game until the owner approves the new one.

## Acceptance checks

- [ ] The stretch can be played in the game, beside the present map.
- [ ] 60 frames a second at 1080p on the card of the owner, measured.
- [ ] Size on disk and time to render measured, with the estimate for the whole continent.
- [ ] Every new action works by button and by key, with tests.
- [ ] The owner approves.

## Implementer report

## Review
