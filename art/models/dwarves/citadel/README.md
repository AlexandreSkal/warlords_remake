# Dwarf Citadel, level 1 (T183)

Building steps 5 to 7. Metres, front -Y, up +Z, 14 m wide, ground at 0. Heavy
files are in the Hub (`model/*`, `animation/construction`), not in git.

| File | What it does |
|---|---|
| `shape.py` | Curves of walls, domes, ring, roof and openings, fitted to the Tripo model; the texture layout |
| `works.py` | The building site: every piece with its start, end and path |
| `bake.py` | High model -> one 4096 px picture set (colour, normal, ORM) |
| `make_light.py` | Finished building: `citadel-light.glb` |
| `make_site.py` | Stages 1 and 2, the building mesh, the film |
| `verify.py` | Checks, plain Python |

```
blender -b -P bake.py -- <high.glb> <roof.png> <timber.png> <out> 4096
blender -b -P make_light.py -- <out> <out>
blender -b -P make_site.py -- stages <out> <out> <dir with Run, Attack, Idle .glb>
PART=1/4 blender -b -P make_site.py -- film <out> <frames> <same dir>
python3 verify.py
```

| Model | Triangles |
|---|---|
| High (Tripo, source only) | 998,122 |
| Finished | 3,204 |
| Stage 1, with crane and stock | 3,532 |
| Stage 2, with crane, scaffolding and stock | 11,700 |
| Building mesh, all pieces | 23,456 (limit 15,000 is for what stands in the game; see below) |

- One number drives everything: progress 0..1. Stage 1 is 0.30, stage 2 is
  0.56. Walls are loose brick blocks cut on the joints of the picture, so they
  match the finished building. Work can stop or run backwards.
- `citadel-build.glb` has each piece's start and end in the second texture
  coordinate. In the game a material can hide a piece outside its hours; the
  wheel, the load and the domes also move. That part is not built yet.
- The four side pictures do not show the roof, so Tripo made it blue. The roof
  has its own picture (`art/concepts/dwarves/citadel/texture-prompt.txt`).
- Brickwork hidden behind the towers is copied from the back wall. Bricks and
  footing are corrected to the colours of the approved concept.
- Banners and barrels of the concept are loose props, not made yet. The masons
  in the pictures play clips of the Dwarf Runner: there are no work clips yet.
