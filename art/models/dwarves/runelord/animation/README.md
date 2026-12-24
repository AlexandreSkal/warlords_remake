# RuneLord, clips (T216)

Art step 8, after the WBC2 unit ADOX, on the shared skeleton. The files are in
the Hub under `animation/*`. All clips are in place, 24 fps.

```
blender -b --python-exit-code 1 -P make_clips.py -- <dir with runelord.blend and grip.json of rig/body> <out dir>
blender -b --python-exit-code 1 -P export.py     -- <out dir>
blender -b --python-exit-code 1 -P verify.py     -- <out dir> <out dir>/A_RuneLord_*.fbx
blender -b <out dir>/runelord-clips.blend -P render.py -- <renders dir> <clip> -90,30 -45,30
python3 film.py <out dir> <renders dir> [<clip> ...]
```

| Clip | WBC2 sheet | Hub slot | What it does |
| --- | --- | --- | --- |
| Walk | own | walk | Loop of 26 frames, 0.90 m (83 cm/s): the captured calm walk of the Dwarf Runner. The staff is a walking stick: it stands on the ground while the left foot carries him. |
| Jog | `w` | jog | Loop of 16 frames, 1.02 m (152 cm/s, his balance speed is 150): a captured heavy run, the staff low at his side. |
| Idle | first frame | idle | Breathes, the staff stands on the ground. In WBC2 he holds it low; upright follows our concept. |
| Attack | `f` | attack | Lifts the staff, sinks, points it with both hands and pushes. The spell leaves on frame 19 of 42 (event `release`). |
| IdleRune | `a` | idle-rune | Scratches a rune in the ground with a wing of the staff, played now and then. |
| Death | `d` | death | The captured fall of the Dwarf Infantry, on his back. Hold the last frame. |

- `clips.json`: frames, loop, event, metres per loop, matching WBC2 frames, motion credits.
- Play Walk at `speed / 0.83 m/s` and Jog at `speed / 1.52 m/s` or the feet slide.
- The spell itself (fire, glow of the runes, the drawn rune) is an effect of the engine, not in the clips.
- In WBC2 the staff flies off when he dies. Here it is part of the one mesh, so
  it falls beside him in his hand.
- Sheet `i` was not used. The duration of a WBC2 sprite frame was not found, so the timing is ours.
- The hand is fixed to the staff, so `rune` (roll of the staff) also sets the bend of the
  wrist. `verify.py` keeps wrists under 80 degrees and the staff out of the body.
