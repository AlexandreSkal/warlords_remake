# Titan (Dwarf), one mesh and its own skeleton (T540)

Art step 7. Files are in the Hub as `model/assembled` and `rig/body`; nothing heavy is in git.
Method and scripts from the Firebat (`../../aafb/rig/`). Metres, 5.6 m high, facing -Y, soles on the floor, in the pose of the light model.

```
B="blender -b --factory-startup --python-exit-code 1 -P"; M=~/Projects/warlords-media/art/dwarves/atdx/model; L=$M/light/v004/light-set.glb
$B join.py   -- $L $M/body/v001/body-multiview.glb $M/bearer/v001/bearer-multiview.glb <out dir> [--draft]     (seconds)
$B rig.py    -- <out dir> <out dir>
$B verify.py -- <out dir> $L
$B show.py   -- <out dir>/atdx.blend <pictures dir> sheet|closeups|poses|skeleton|game [pixels] [pose]
```

- 5,938 triangles, one material: colour 2048 px, normal and ORM 1024 px; 3,267 points. The four bearers, the shields, the poles and the
  two shoulder pads each share one part of the picture.
- **Five men in 34 bones** (limit 35). The bearers of a pair stand side by side, so hips, knees, ankles and shoulders lie on the same
  lines across the group: one bone in the middle turns both. **These bones may only turn about X**; about Y or Z they would swing the men round
  the middle. The pair always steps alike, left with left. Front and rear pair are free of each other.

```
root
  body                                 throne, poles, standard and the king's lap; stiff
    banner                             both cloths, + about X swings them back
    spine_01, spine_02                 the king's waist and chest
      head                             with the helmet
      clavicle_l/r                     with the shoulder pad, stiff
        upperarm, lowerarm, hand       + about X bends the elbow; the hammer is stiff on hand_r
  front, rear                          hips and trunk of a pair, with the arm that holds the pole
    front_thigh_l/r, _calf_, _foot_    rear_* the same
    front_arm                          the two arms with the shields
    head_fl, head_fr                   one for each man, free to turn; rear: head_rl, head_rr
```

- Weights come from the T-pose: `join.py` looks up where each point lay in the Tripo model (attribute `tpose`), because in the pose of
  the game arms, lap and chest touch.
- **The king's arms were grown together with lap and belly** in the light model. `part_limbs` cuts them free and closes the wounds, each with one
  colour from its edge: a plain dark patch on his left thigh, a gold one on the right knee. Small holes stay in the armpits, not seen in the poses.
- For step 8 start from `poses.py`: `make()` holds feet and fists in place (`feet`, `fists`) and the left fist stays on the thigh.
  - Raise the hips of a pair and `body` by the same amount, or the pole leaves shoulder and hand. The same step in both pairs keeps the throne level.
  - When the hammer goes up, turn `clavicle_r` about X by -20 to -24 too, or the arm comes through the pad.
  - The king may turn his head and chest about 19 degrees together; at 33 a wing of the helmet cuts the back of the throne.
- `gpu_units.py` measures the speed of a walk at `ball_l` and `ball_r`, which this skeleton does not have: give the speeds in a file, as the
  Griffon does (`fly_speeds`), or teach it other bones in step 9. Its balance speed is 11.
- WBC2 bursts the group in dust and splinters; `fallen` shows that the men can also fall and the throne drop. The owner chooses in step 8.
- Size is still open (T518): all this is at 5.6 m. For bearers of 1.40 m scale everything by 0.765 when it is exported.
- Not in Unreal yet.
- `rig/body` v002 (T559): `rig.py` weights only the two cloths to `banner`. In v001 the iron cone and the bar ends swung with them and stretched.
- Clips: `../animation/README.md` (T559).
