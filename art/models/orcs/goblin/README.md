# Goblin of the Orcs (T669)

Base of the group `green-small`: the Goblin Shaman and the goblin of the Gobshooter start from this body. Files in the Hub, editable ones in
`~/Projects/warlords-media/orcs/t669/`. Light pieces: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5, one run, `01a2c714-3cf4-79f1-9112-dd1afa02ac0b`, 145,942 triangles, then `mend.py` and `teeth.py` | 5,548 |
| club | `make_club.py` from its two views, no credits | 296 |

```
npx @gltf-transform/cli copy <tripo raw>.glb dec.glb
blender -b --factory-startup -P light/mend.py -- dec.glb mended.glb                  # pegs, left tusk, eyes, colours
python3 -I ../../barbarians/units/tune.py mended.glb body-bake.glb                   # gloss
blender -b --factory-startup -P light/teeth.py -- body-bake.glb body-high.glb 12     # the high model of the Hub
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- body-bake.glb <out> body 5530 .69 from=.79 blue=36456B more=.026,.055,.034,1.7 near=.0 unwrap=45 hands=1.5 more=.043,.342,.058,2.0
blender -b --factory-startup -P light/teeth.py -- <out>/body-light.glb <out>/body-light-with-teeth.glb 4
blender -b --factory-startup -P light/make_club.py -- <repo>/content/art/orcs/goblin/views/club/v001 <out>
```

- `.69`: clothes are smoothed up to there only; higher the fur collar sank into the jerkin. `from=.79` leaves nothing else smoothed.
- `unwrap=45`: with 60 the edge of an ear shared texels with the cap. `near=.0`: all of him is baked from close by, or tusks, buckle and back flap paint what lies behind them.
- `more`: buckle, and face with tusks, keep more triangles. The small teeth come after the bake, which cannot hold them.
- Tripo left a peg under the chin and one on each front edge of the cap, two knobs on the left tusk and nearly no small teeth: `mend.py` has the places.
