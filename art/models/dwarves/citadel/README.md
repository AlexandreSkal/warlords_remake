# Dwarf Citadel, level 1 (T183)

Building steps 5 to 7. Metres, front -Y, up +Z, 14 m wide, ground at 0. Heavy
files are in the Hub (`model/*`, `animation/construction`), not in git.

| File | What it does |
|---|---|
| `shape.py` | Curves, bricks, domes, ring, roof, openings, torches and stores; the texture layout |
| `paint.py` | Composes the pictures from material scans: colour, normal, ORM, glow |
| `works.py` | The building site: every piece with its start, end and path |
| `render.py` | Material, preview ground, day and dusk light, cameras |
| `make_light.py` | Finished building: `citadel-light.glb`, `citadel-lights.json` |
| `make_site.py` | Stages 1 and 2, the building mesh, the film |
| `verify.py` | Checks, plain Python |
| `bake.py`, `tripo_fit.py` | High Tripo model -> pictures; only the domes, ring and door are still used |

```
blender -b -P bake.py -- <high.glb> <roof.png> <timber.png> <baked> 4096
python3 -I paint.py <scans> <baked> <pictures>
blender -b -P make_light.py -- <pictures> <out>
blender -b -P make_site.py -- stages <pictures> <out> <dir with Run, Attack, Idle .glb>
PART=1/4 blender -b -P make_site.py -- film <pictures> <frames> <same dir>
python3 verify.py
```

| Model | v001 | v002 (limit 15,000) |
|---|---|---|
| Finished | 3,204 | 13,084 |
| Stage 1, with crane and stock | 3,532 | 4,368 |
| Stage 2, with crane, scaffolding and stock | 11,700 | 13,262 |
| Building mesh, all pieces | 23,456 | 32,614 (over the limit, see below) |

- Shape: the body is a wide cone, radius 5.4 m at the ground and 3.4 m under
  the ring (owner, 2026-12-23: the first one looked like a cylinder).
- Walls: each brick takes a real brick of the scan. The length of a course is
  fitted to its circle, so there is no seam. Some bricks stand out 2 to 5 cm.
- Tone: the vertex colour (`Tone`, `COLOR_0`) multiplies the picture: age of
  each brick, damp and moss at the foot, soot under the metal, dirt in corners.
- One material. The glow picture lights windows, slits, flames and embers;
  `citadel-lights.json` has the places for real lights. Flames are still
  shapes: in the game they need particles and flicker, the chimney smoke too.
- Scans: Poly Haven (polyhaven.com, CC0), 2k jpg `diff`, `nor_gl`, `disp`,
  `ao`, `rough`: `white_sandstone_bricks` (tinted), `sandstone_blocks_05`,
  `grey_stone_path`, `weathered_brown_planks`, `rough_wood`, `brown_mud`,
  `brown_mud_leaves_01`. Named `<asset>_<map>.jpg` in one folder, not in git.
- One number drives everything: progress 0..1. Stage 1 is 0.30, stage 2 is
  0.56. The site uses the bricks of the finished house. Work can stop or run
  backwards.
- `citadel-build.glb` has each piece's start and end in the second texture
  coordinate. In the game a material can hide a piece outside its hours; the
  wheel, the load and the domes also move. That part is not built yet.
- The ground in the pictures is only a preview. In the game the trodden earth
  round the house and the path are a decal.
- The masons in the pictures play clips of the Dwarf Runner: there are no work
  clips yet.
