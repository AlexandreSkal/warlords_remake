# Rune Elder, joined and rigged (T604, T613, T617, T700)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git. Metres, 1.50 m tall,
facing -Y, T-pose. The body is `model/body` v004 (T700), drawn with the proportions of the Dwarf Hero: `../high/hero_shape.py` is not
needed any more. The light body has 4,540 triangles: the hands, the boots and the lining made here cost about 550.

```
blender -b --factory-startup -P ../../hero-bodies/make_light.py -- <model/body v004 glb> <light dir> body 4540 .65 .60:.77
blender -b --factory-startup --python-exit-code 1 -P join.py   -- <light dir with weapon- and standard-light.glb> <out dir> [--shape]
blender -b --factory-startup --python-exit-code 1 -P rig.py    -- <out dir> <out dir> [--show]
blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir>
blender -b --factory-startup -P show.py -- <out dir>/rune-elder.blend <picture dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- Two meshes: body with the standard (5,560 triangles, colour 2048 px, normal and ORM 1024 px) and the rod (438, its own
  1024 px set), 5,998 together, limit 6,000. **The rod is never joined** (owner, 2026-12-28): `SM_RuneRod.fbx`, origin in the
  hand, haft +Z to the head. In the blend it hangs on `weapon_r`: its +Z along the bone's +Y, its +X to the bone's +Z. Another
  weapon with the same origin and axes fits in its place.
- `join.py` closes both hands (`finger` of `bend_hand`: his palm is much thicker than his fingers), slims both hafts to
  4.9 cm, evens out the worn patch on the blue panel and gives the robe 1.5 cm more room behind it, and 1.2 cm between the robe and its lining at the back.
- The rod is held 16.5 cm above its lower end, on the leather. The standard is held at 0.84 m, as the Dwarf Hero
  does. With the hand at that height its spike stands on the ground.
- `rig.py`: the 23 shared bones, the eight of the Dwarf Hero (`weapon_r`, `weapon_l`, six for the cloth of the standard) and two for the
  robe, `robe_f` and `robe_b` (`robe.py`, T617), 33, limit 35.
- In the light body the outer side of the boots IS the wall of the robe. `rig.py` cuts the boots level under the hem, gives them shafts
  up to the knees, takes the rest of them out of the robe and lines its bare wall. Look at both sides of the robe if the body changes.
- The mouth of the sleeve never turns with the hand. Braids go with the head above and lie on the chest below; the stone plate is stiff.
- `verify.py` (T617): only skin that shows is measured for stretching, and the robe below the belt may stretch 4 cm more than the rest.
- For step 8: start from `poses.py`. Keep the hand of the standard within 0.41 m of the middle and outside 0.34,
  where the robe is.
- For step 9: `import_light_unit.py` knows only units of one mesh. The rod as a second mesh on `weapon_r` is still to be made
  there, for all hero bodies.
