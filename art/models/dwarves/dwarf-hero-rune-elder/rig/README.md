# Rune Elder, joined and rigged (T604)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git. Metres, 1.50 m tall,
facing -Y, T-pose. The light body is made again with 4,690 triangles: closing the hands costs about 330.

```
blender -b --factory-startup -P ../../hero-bodies/make_light.py -- <model/body glb> <light dir> body 4690 .58
blender -b --factory-startup --python-exit-code 1 -P join.py   -- <light dir with weapon- and standard-light.glb> <out dir> [--shape]
blender -b --factory-startup --python-exit-code 1 -P rig.py    -- <out dir> <out dir> [--show]
blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir>
blender -b --factory-startup -P show.py -- <out dir>/rune-elder.blend <picture dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- Two meshes: body with the standard (5,514 triangles, colour 2048 px, normal and ORM 1024 px) and the rod (438, its own
  1024 px set), 5,952 together, limit 6,000. **The rod is never joined** (owner, 2026-12-28): `SM_RuneRod.fbx`, origin in the
  hand, haft +Z to the head. In the blend it hangs on `weapon_r`: its +Z along the bone's +Y, its +X to the bone's +Z. Another
  weapon with the same origin and axes fits in its place.
- `join.py` closes both hands (`finger` of `bend_hand`: his palm is much thicker than his fingers), slims both hafts to
  5.3 cm, evens out the worn patch on the blue panel and gives the robe 1.5 cm more room behind it.
- The rod is held 17.5 cm above its lower end, on the leather. The standard is held at 0.79 m, 5 cm lower than the Dwarf Hero
  does, or its loose end lies on his fingers. With the hand at that height its spike stands on the ground.
- `rig.py`: the 23 shared bones and the eight of the Dwarf Hero (`weapon_r`, `weapon_l`, six for the cloth of the standard,
  from his `banner.py`), 31, limit 35.
- The robe has no bones: it follows both thighs, more at the hem, and behind a little the shins. The boots stay inside in a
  long step. The mouth of the sleeve never turns with the hand. Braids go with the head above and lie on the chest below;
  the stone plate is stiff.
- For step 8: start from `poses.py`. Arms 0.45 m long: keep the hand of the standard within 0.48 m of the middle and
  outside 0.42, where the robe is.
- For step 9: `import_light_unit.py` knows only units of one mesh. The rod as a second mesh on `weapon_r` is still to be made
  there, for all hero bodies.
