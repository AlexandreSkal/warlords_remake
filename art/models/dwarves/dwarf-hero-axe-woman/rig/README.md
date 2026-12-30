# Axe Woman: body, axe and skeleton (T606, T609, T612)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git. Metres, 1.44 m tall, facing -Y,
T-pose. The light body is made again with 4,700 triangles: closing the hands and freeing the cape cost about 330.

```
blender -b --factory-startup -P ../../hero-bodies/make_light.py -- <model/body v002 glb> <light dir> body 4700
cp <weapon-light.glb of model/light v002> <standard-light.glb of the Dwarf Hero, model/light> <light dir>
blender -b --factory-startup --python-exit-code 1 -P join.py   -- <light dir> <out dir> [--shape]
blender -b --factory-startup --python-exit-code 1 -P rig.py    -- <out dir> <out dir>
blender -b --factory-startup --python-exit-code 1 -P verify.py -- <out dir>
blender -b --factory-startup -P show.py -- <out dir>/axe-woman.blend <picture dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- **The axe is never joined** (owner, 2026-12-28): `WarAxe`, 440 triangles, own material and 1024 px set, origin at the grip, haft +Z,
  blade +X, on the empty `socket_weapon_r`. `SK_AxeWoman.fbx` has body and standard, `SM_WarAxe.fbx` the axe alone. So she has two
  meshes and two materials; the unit standard allows one, but heroes may hold one loose piece (`heroLimits`). In Unreal it is `gear` in `unreal/units/dwarf-hero-axe-woman.json` (T616).
- 34 bones, limit 35: the 23 shared ones, `weapon_r`, `weapon_l`, the six of the banner (`add_cloth()` in the Dwarf Hero's `banner.py`)
  and `cape_01` to `cape_03` under `spine_03`. Without keys the cape follows the chest.
- `free_cape()` in `join.py`: in the light model the cape had grown onto the coat and tore when it swung. It is cut along its border and
  both sides are closed; the new faces of the coat behind it are plain grey. On the shoulder the coat stays open under the cape.
- `small_head()` (T612, `rig/body` v003): the head at 0.82 of its size in `model/light`, as the owner asked. She was 4.4 heads tall;
  now 5.2, the rule of `style.json` and near the other dwarfs. Body and joints stay, so she is 1.44 m, not 1.50. The inner rims of cap
  and cape move in with the hair, or their cut sides show. `model/body` and `model/light` in the Hub still have the large head.
- `free_hair()` (T609, `rig/body` v002): the hair had grown onto the steel cap of the right shoulder and stretched up to 14 cm in the
  clips. It is cut free the same way. The boots got softer weights at ankle and toes, or they tore when she kneels.
- The coat reaches her knees; its hem follows the thighs by 85%. The braids leave the head under the jaw and lie on the chest.
- For poses: start from `poses.py`; `swing()` turns the cape, + is away from her back. Her legs are short (thigh 0.27 m, calf 0.23 m):
  measure the stride again. From the left front the banner hides part of her face in `guard` and `stride`: lean the pole outward.
