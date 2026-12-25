# RuneLord, clips (T216, T218)

Art step 8, after the WBC2 unit ADOX, on the shared skeleton. The files are in
the Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir with runelord.blend and grip.json of rig/body v002> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_RuneLord_*.fbx
blender -b <out dir>/runelord-clips.blend -P render.py -- <renders dir> <clip> -90,30 -45,30
python3 film.py <out dir> <renders dir> [<clip> ...]
```

The owner asked for the movement of the original (2026-12-24), so v002 follows the
sheets frame by frame; v001 held the staff upright and kept it in his hand when he died.

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | `w` | walk | Loop of 26 frames, 0.90 m (83 cm/s): the captured calm walk of the Dwarf Runner, the staff low at his side. |
| Jog | own | jog | Loop of 16 frames, 1.02 m (152 cm/s): a captured heavy run, the staff as in the walk. WBC2 has only the walk. |
| Sprint | own | sprint | Loop of 20 frames, 2.76 m: 331 cm/s, the staff as in the walk: the run of the match (T324). |
| Idle | first frame | idle | The staff low at his side, its head ahead; the breathing is ours. |
| Attack | `f` | attack | Sinks on both feet, bends over the staff, pushes it with both hands and holds. The spell leaves on frame 19 of 42 (event `release`). |
| IdleRune | `a` | idle-rune | Sets the head of the staff on the ground and sweeps it to his right, following it with his eyes. |
| Death | `d` | death | Doubled over, thrown up and back, legs in the air, ends on his back. The staff leaves his hand from frame 11 and lands at his right. Hold the last frame. |

- `clips.json`: frames, loop, event, metres per loop, matching WBC2 frames, motion credits.
- Play Walk at `speed / 0.83 m/s` and Jog at `speed / 1.52 m/s` or the feet slide.
- The staff has its own bone `weapon_r` under `hand_r` (`../rig/free_staff.py`). It
  only moves in Death; in the other clips it rests in the hand.
- The spell itself (fire, glow of the runes, a mark on the ground) is an effect of the engine, not in the clips.
- Sheet `i` was not used. The duration of a WBC2 sprite frame was not found, so the timing is ours.
- `rune` (roll of the staff) also sets the bend of the wrist. `verify.py` keeps
  wrists under 80 degrees and the staff out of the body.
- Sprint is the captured run of the Dwarf Runner with a stride for his own speed in the
  match (`content/mechanics/move-speed.json`, T324); the back is held calmer and more upright, and the stride is shorter: he walks 286 cm/s.
  WBC2 has no sheet for it.
