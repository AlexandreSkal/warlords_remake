# Giant Bat (WBC2 `AABA`)

The Firebat (`dwarves/aafb`) with a slimmer body and colours of its own: same mesh, weights and 18 bones, no Tripo run (T671).

- `shape.py`: what makes it another bat, points and colours. The only file to change for the look.
- `make_bat.py`: the light model with bones, 5,026 triangles. `high_set.py`: the high detail pieces and the light set. `pieces.py`: straight pictures.
- `animation/`: Idle, Walk, Run and the fall of the Firebat; the bite is new and lands on frame 15 of 34.
- `build.sh <work folder>` makes and checks all of it; start it with `agents/with-ram.py 8 --`.

Drawings: `art/concepts/orcs/giant-bat/`. They are painted over the pictures of `pieces.py`, so concept and model stay one bat.
State and what is left: `tasks/T671-orcs-giant-bat.md`.
