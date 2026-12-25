# Minotaur, high detail flail and light model (T304)

Art steps 5 and 6. Files are in the Hub as `model/body`, `model/flail` and
`model/light`; nothing heavy is in git. Axes: front +X, up +Z. `bake.py` and
`verify.py` of the Dwarf Infantry (`../../../dwarves/dwarf-infantry/light/`) are reused.

| Piece | Triangles | How |
|---|---|---|
| Body | 5,110 | `make_light_body.py`: Tripo model closed with voxels and reduced, baked at 2048 px |
| Flail | 884 | `make_flail.py`: planned faces, baked at 1024 px |
| **Total** | **5,994** | limit 6,000 |

```
blender -b -P make_light_body.py -- <body high.glb> <out dir> [triangles]
blender -b -P make_flail.py -- <out dir>
blender -b -P make_set.py -- <out dir> <set.glb>
blender -b -P ../../../dwarves/dwarf-infantry/light/verify.py -- <out dir> body flail
```

- The high detail flail is not from Tripo: `views/flail` are renders of the solid in
  `../flail_views.py`, so the solid itself is exact and costs no credits.
- Locks of the mane curl into loops under the ears; the script fills them before reducing.
- For step 7: the flail is 1.34 m for a body of 2.10 m to the horn tips, grip 9.8 cm
  thick; close the right hand round it. Its links, ball and studs are separate shells, so
  the chain can follow its own bones or stay stiff. Only 6 triangles are to spare; faces hidden
  in the fist or under the coat can go when joining.
- The coat is open: look at armpits, thighs and hem in the walk.
