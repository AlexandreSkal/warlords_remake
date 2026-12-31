# Walls and gates (T592, T692)

The two walls of the approved concept (`common/walls`, `concept/character` v003), made in Blender from code, without Tripo:
stone that shooters stand on, and logs with roofed blocks. One picture set and one material for each wall.

The third, `bone` (T692), is the wall of the evil races, after the approved `orcs/bone-walls`: earth, leg bones and skulls. Its pieces are in
`bone.py`, on the same grid. Every block is whole on all its sides, so it has no `Merlon`, `Steps` or `Brazier`; `Free` and `FreeOne` are sections
with open ends, only for pictures. Another race gets it with `"wall": {"of": "bone"}` in `content/balance/buildings/`.

| File | What it does |
|---|---|
| `kit.py` | Every piece, each part twice: with all detail, and with few faces. Also when a part comes during the work. |
| `elf.py` | The look of the High Elves on the pieces of the stone wall. |
| `bone.py` | The pieces of the bone wall, its materials, earth lumps and bound scaffold. |
| `make_wall_skull.py` | The skull of that wall, from the ogre skull of the Totem: mouth open, no embers; `wall_skull.npz` is its light twin, the detailed ones are in `warlords-media/art/orcs/bone-walls/work/skull/`. |
| `look.py` | Pictures of the detailed pieces: the four sides, the game camera. |
| `make_light.py` | Bakes the detail onto the light parts: `mine_{color,orm,normal}.png`, `<Piece>.glb`, `<Piece>Site.glb`. About 2 min for each wall. |
| `look_light.py` | Pictures, film, Hub models and card pictures of what the game gets, finished or at any progress. |
| `make_high.py` | The detailed line as a model for the Hub: worn shapes and baked materials, each stone in the shade it has in the light model (T605). About 3 min for each wall. |

`elf` (T704) is the stone wall in the look of the High Elves, after the approved `high-elves/walls`: `elf.py` changes materials, arch, band and shield (a crescent)
and hangs golden balls under the blocks; pieces, sizes and rules stay those of stone. A block has 1,242 triangles, for its balls. Not in Unreal yet.

Textures: CC0 from Poly Haven, as the other common buildings (`~/Projects/warlords-media/rescued-2026-12-30/warlords-T352/tex`).

## The pieces

2 m of the art for each cell, shown at half in the match. Made along X, the front at -Y, the foot at 0.

- `Post`: the square block at ends, corners, crossings and beside gates; doors at its front and back.
- `Section`: 4 m between two blocks; the courses are toothed, so that they lock. `Aslant`: 5.66 m, for a wall at 45 degrees.
- Put on a finished block, for each side: `Steps` up from a straight stone section, `Stub` into an aslant one, `Merlon` where nothing
  stands. `Brazier` with its fire beside a gate.
- `Gate`: 8 m with an opening, and two `Leaf` that swing.
- `<Piece>Site`: the same with scaffold and unfinished courses; the hours of a part are in the second texture coordinates.

There is no crane as on the other sites: a piece is 2 m long and a line has many.

## Into the game

1. `make_light.py -- <textures> <light> stone`, `wood` and `bone` (this one takes 6 GB).
2. `unreal/scripts/blender/export_walls.py -- <light> WarlordsSpike/SourceArt/Walls`.
3. Rubble of stone and wood: for `StonePost`, `StoneGate`, `WoodPost` and `WoodGate` a folder of that name with its `SM_<name>.fbx`, then
   `make_rubble.py -- <folder>`; copy `SM_<name>Rubble.fbx` to `SourceArt/Walls`. Bone has its own ruins, `PostRubble` and `GateRubble`
   in `bone.py`, written with the other pieces.
4. `unreal/scripts/headless.sh "scripts/ue/import_walls.py"`, or `"scripts/ue/import_walls.py Bone"` for one wall alone. `Buildings/WarWallLook.cpp` puts the pieces together.

Triangles: a stone block 234, section 158, gate 280; a wooden block 1,679, section 606, gate 148; at most 1,774 on a site.
A bone block 4,542, section 3,396, gate about 5,200; about 5,650 on a site.
The pictures on the cards of stone and wood are `look_light.py ... card,card-gate 512`, made smaller to 256; those of bone are painted (`art/concepts/ui/card-style/`).
