# Daemon, clips (T332)

Art step 8. The clips of T313 followed the WBC2 sheets and looked stiff; the owner (2026-12-25)
let go of that model. These follow how a heavy bat-winged body flies and how a whip is thrown.
Files are in the Hub under `animation/*`. In place, 24 fps. He always flies: **the height is in
the clips** (pelvis about 2.9 m).

```
../rig/longer_lash.py                       # once: rig/body v001 -> v002, see ../rig/README.md
./build.sh <dir of rig/body v002> <out dir> # clips, export, checks; one Blender per clip
blender -b <out dir>/clip-Attack.blend -P render.py -- <renders> Attack -90,30 -45,30 size=480
python3 film.py <out dir> <renders> <dir with the older films, or -> Attack
```

| Clip | Frames | What it does |
| --- | --- | --- |
| Idle | 64, loop | Hangs under his wings: chest up, one knee drawn up, feet limp. Two beats, 1.3 s each, the second softer. |
| Walk | 52, loop | Leans 35 degrees, legs begin to trail. For 300 cm/s (`flySpeed`). |
| Run | 40, loop | Hips 62 and chest 52 degrees, one knee bent, whip trailing. For 600 cm/s, his balance speed. |
| Attack | 56 | Overhead throw of the whip. `hit`: frame 28, the tip is 3.4 m ahead and 1.4 m up, then falls to 0.8 m. |
| Death | 64 | Struck, thrown back, falls on his chest, the wings come down last. Still from frame 56. |

## Why it moves like this

- **Wing**: down open and faster, up folded and slower. The wrist follows the shoulder and the tip
  follows the wrist, so the air bends the wing up on the way down. Bats fold mostly on the upstroke,
  and most in slow flight. Stroke tilted: down and forward.
- **Body**: each beat throws him up (12 to 13 cm); chest, hips, thighs, shins and feet follow one after
  another. Upright when slow, long when fast, chest always higher than the hips.
- **Whip**: he sinks and turns away, then hips, chest, elbow and hand come one after another; the lash
  lies behind him, the hand stops at frame 26 and the wave runs to the tip. The lash has no keys:
  `lash.py` simulates it as a rope of 24 pieces, in every clip.
- **Keys** (Attack, Death) are smooth through a key and each part has its own frames. In T313 every
  part stopped at the same key: that was the stiffness.

Sources (read as search summaries, the full papers were not open to us): wing folding of bats
<https://pmc.ncbi.nlm.nih.gov/articles/PMC3385481>, <https://cob.silverchair.com/jeb/article-pdf/214/9/1546/1279044/1546.pdf>;
wing cycles of film dragons <https://research.dreamworks.com/wp-content/uploads/2019/10/talk_multiplexing_stage2.pdf>;
birds <https://www.animationmentor.com/blog/tutorial-how-to-animate-birds-in-flight/>;
people throwing a bullwhip <https://pmc.ncbi.nlm.nih.gov/articles/PMC9533004>, <https://www.sciencenews.org/article/whips-and-dinosaur-tails>.
The angles, times and amplitudes are ours, set by eye.

## For step 9 and 10

In Unreal since T389 (`unreal/units/daemon.json`), which does the first two points.

- No feet on the ground to measure: the import must take his speeds from `flySpeed` in `clips.json`.
- Life bar and click area must go up to him; a shadow on the ground shows where he is.
- At the hit the lash is 3.4 m ahead. Check the distance at which he stops in front of an enemy.
- In Attack and Death up to 3 % of a wing may brush an arm for a frame; in the loops at most 1 %.
