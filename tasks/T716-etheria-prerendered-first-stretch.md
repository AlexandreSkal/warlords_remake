---
id: T716
title: Campaign map of Etheria as a pre-rendered 3D world, first stretch
status: review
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
waiting_on: owner
owner_action: Play it in the game (start menu, Campaign of Etheria (C), then New map (M)) and say whether the whole continent is made like this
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

## Owner after the first try (2026-12-31)

- No landmarks for now, only the castles of the capitals (instead of decision 9); other details come later. Their clearings are still in the tiles:
  leave ordinary places out of `region.py --places` before the next long render.
- The sword stands in the middle of the province. What can be attacked glitters much more. Banners are seen from afar, and the lands take the
  colour of who holds them, so that one sees at any zoom what is taken.
- "Example (E)" shows lands taken late in a campaign, only to look at; it is never saved.

## Details on the map (owner, 2026-12-31)

- Details that belong to the ground are made before the long render; what the game draws over it can come later.
- The land of Lord Antharg in the south-east (Realms of Plague, Mirefen, Sunken March, Fever Marsh) is a swamp, as in WBC2, not a meadow.
- Small villages from the buildings of the base, seen only from near, few and only by the Orcs, to try them.
- Made too: roads between the provinces with bridges, darker rivers with wet banks, a crater in Western Kor. The clearings of the old landmarks are gone.

## Acceptance checks

- [x] The stretch can be played in the game, beside the present map (M).
- [x] 60 frames a second at 1080p on the card of the owner, measured.
- [x] Size on disk and time to render measured, with the estimate for the whole continent.
- [x] Every new action works by button and by key, with tests (H the capital, M the other map).
- [ ] The owner approves.

## Implementer report

- Pipeline in `art/models/world/etheria/atlas/`, see its `README.md`. The whole continent is there at 40 pixels a unit, the stretch at 160. Outside
  the stretch the map is therefore blurred from near; that is the next task, not a fault.
- Game: `Hud/WarAtlas` (tiles in the background, a coarser one stands in), `Hud/SWarCampaignAtlas.cpp`, `etheria/atlas/` for shapes, places, figures.
- Measured without a window, 300 frames each: 1.7 ms a frame near and 3.0 ms on the whole map at 1080p; 1.7 and 4.5 ms at 3840x2160. Before the match
  under the map was left out it was 11.6 and 18.2 ms. The first map gains the same.
- Tiles: 47 MB now. Estimate for the whole continent at 160: about 350 MB, about two hours of Blender on the processor in parts, 9 to 11 GB of memory.
- Repaired on the way: `ReadShrinking` sent a texture to the render thread while its smaller versions were still added. It was there before, and
  crashed the game once when the reading became faster.
- `check_atlas.steps` (with the example) looks at the map, `play_match.sh --campaign` still passes with both battles.
- All tests of `Warlords.Game` passed in the worktree. No independent critic has looked at it.
- Not made: falling snow in the north, smoke and lava at the Daemons (outside the stretch); the sea has glints but no waves. Eight races show their old
  castle figure, as agreed.

## Review
