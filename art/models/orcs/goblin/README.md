# Goblin of the Orcs (T669)

Base of the group `green-small`: the Goblin Shaman and the goblin of the Gobshooter start from this body. Files in the Hub, editable ones in
`~/Projects/warlords-media/orcs/t669/`. Light pieces: front +X, up +Z, longest side 1.

| Piece | High | Light |
|---|---|---|
| body | Tripo HD v3.5, one run, `01a2c714-3cf4-79f1-9112-dd1afa02ac0b`, 145,942 triangles, then `mend.py` | 5,560 |
| club | `make_club.py` from its two views, no credits | 296 |

```
npx @gltf-transform/cli copy <tripo raw>.glb dec.glb
blender -b --factory-startup -P light/mend.py -- dec.glb mended.glb                  # two knobs on the left tusk
python3 -I ../../barbarians/units/tune.py mended.glb body-high.glb                   # gloss
blender -b --factory-startup -P ../../dwarves/hero-bodies/make_light.py -- body-high.glb <out> body 5560 from=.79 blue=36456B more=.034,.338,.045,1.9 near=.80 unwrap=45
blender -b --factory-startup -P light/make_club.py -- <repo>/content/art/orcs/goblin/views/club/v001 <out>
```

- `unwrap=45`: with 60 the edge of an ear shared texels with the cap. `near=.80`: the head is baked from close by, or the tusks paint the cheeks.
- `more`: tusks keep more triangles.
