---
id: T689
title: Hovel of the Orcs, from the approved sides to the Unreal game
status: review
implementer: claude
reviewer: owner
branch: claude/T689-hovel-do-everything
depends_on: [T633, T666, T667]
area: [art, gameplay]
scope: [content/art/orcs/hovel/**, content/art/shared-parts.json, content/balance/buildings/orcs.json, art/models/orcs/buildings/**, art/models/humans/buildings/show.py, art/concepts/orcs/buildings/hovel/**, content/ui/pictures/**, art/concepts/ui/card-style/**, unreal/NOTES.md, tasks/T689-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
---

## Goal

Owner, 2026-12-30 (Hub, "Do everything"): the Hovel, all that is left: construction stages, 3D, animation, Unreal, picture, effects. The
`art-reviewer` approves in the place of the owner, only for `orcs/hovel`.

## Decisions

- One solid by script with the kit of the Orc buildings (T667), no Tripo, no credits: `art/models/orcs/buildings/hovel.py`. Stages, light model
  and work come from it. `concept/character` and `views/body`, approved by the owner, are not made again.
- The sheet shows two spears from the front and three from behind, the left side three: there are three, the third hides behind the others from the front.
- It stands turned by 45 degrees on its plot: the camera of the match looks from the corner, and so sees door and shield as the sheet and WBC2
  do. The path then lies on the column of cells its footprint leaves free.
- The plot (5 x 3 cells) is less deep than the round hut: `over` in `content/balance/buildings/orcs.json`, as other buildings have it.

## Reuse list

Passed by the reviewer. `art-cli.js step` prints the kit of the Orcs only. Looked for: spear pike lance shield chimney pipe door cloth banner straw.

| Part | Proposal | From |
|---|---|---|
| Mud wall with doorway | reuse | `shaped.shaped_wall` (Shaman's Hut); its picture `mudfold` is new, out of the approved sides (`mudwall` of the Prison reads as split stone here) |
| Straw roof | adapt | `round.straw_dome` of the Battleyard with thin pointed tufts in place of its broad ones, and a round cap |
| Red ropes | reuse | `redrope`, `round.ring_tube` (Battleyard) |
| Logs, rafters, rope, plank and iron pictures | reuse | `kit.log`, `kit.tube`, the shared sheet |
| Torn blue strips | reuse | `shaped.cloth` (Shaman's Hut) |
| Path of flat stones | reuse | `shaped.flat_stone` |
| Ring of flat stones round the foot | new by script | `kit.stone` makes boulders; these are close-set slabs |
| Spears | adapt | the shape of `barbarians/titan-barbarian model/spear@v001` (iron head) with the barbs and blue windings of the sheet, few triangles and the shared sheet of pictures; the flint spears of the Barbarians would show another race |
| Shield of pale hide with the blue cross | new by script | `kit.shield` has the sign of the horde, `orcs/wolfrider model/shield@v001` a patch of fur on bare boards, `old_shield` of `goblin_tower.py` wedges and a big boss; the cross identifies this house in WBC2 |
| Door of raw planks with a slanted brace | new by script | `plankdoor` and `archdoor` have bands of bone or iron painted on; the doors of `battleyard.py` and `shamans_hut.py` are written for their own walls |
| Iron chimney | reuse | `turned`, picture `oldiron` of the Prison |
| Scaffold, crane, work, export, film | reuse | `kit/site_orcs.py`; sheaves of straw (`sheaf`) are new in the kit |
| What a destroyed one leaves | adapt | `kit/run.py ruin` with `ruin` of `hovel.py`, after the Battleyard: `make_rubble.py` left loose shards |

## Done and next

| Part | State |
|---|---|
| Solid, work, checks | 12,164 triangles (limit 15,000); scaffold 0 touch; movement 0.02 mm; backs 15 of 45,695 rays |
| Construction stages | v001 refused: the straw sheaves read as logs. v002 (loose stalks; also a smeared wall, flat stones, a tan shield) approved by the reviewer |
| 3D, film | v001 refused: the wall had lost the folds and the lime of the approved sides. v002 has them as a picture of its own, `mudfold`; stages v003 with the same wall. All approved by the reviewer. Kept remark: pinholes in the straw by the top rope, 11 cm² at match size from behind |
| Card | `picture/card` v001 approved by the reviewer, in the game |
| Unreal | `/Game/Warlords/Hovel`: 12,164 / 6,080 / 2,190 triangles by distance, work by `Progress`, own ruin, smoke, colour of the side on cross, windings and cloth. `model/assembled` v001 (match, stages, ruin, red side, film) approved by the reviewer. Imported in the primary checkout too |
| Sheet of pictures | the primary has the one of `main` at 2aeab6e0 (with `thatch`, T688): `ember` moved, used only by the Shaman's Hut, which must be exported after that |
| Tests in the primary | `Warlords.Game.Orcs` + `Buildings` 62 ok (every card of the Kobold by button and by key), `Hud.Screen` Build, InHand, Select, Faces, Panels ok; a match looked at. Not run: the other tests of the screen |
| Next | the owner looks at it in the game and marks the step `game` |

Remarks of the reviewer, not blocking: pinholes in the straw by the top rope (close them at the next export); the tops of the broken walls of the ruin are flat;
the path stones have pointed facets from near; the blue looks cobalt in the shade, as in the other Orc buildings (material they share).

To prove the colour of another side in a picture, stop the tick of the building first: `RTSBuilding::Show` writes the colour again in every frame.

VFX: none, it has no attack and no spells.
