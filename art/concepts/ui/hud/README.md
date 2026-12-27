# HUD proposals (T532)

Mock-ups at 1920x1080 over a real capture of the match, not the game itself.

- `v001/<proposal>-<state>.jpg`: a corners, b hero first, c floating strip; states hero, army, citadel, build, spells.
- `mock.html?p=b&s=build` draws one; `render.mjs <folder>` draws all and prints the part of the
  screen each covers and any text that does not fit (set `HUB` to a `hub/` with node_modules).
- `make_assets.py` cuts `assets/` out of approved art; run from the repository root.

Stand-ins: the hero wears the Dwarf Lord's picture; spell signs, minimap and match numbers are made up.
Costs, stats, mana and command keys are ours. F1-F4 and the Q-Y spell keys are proposals.
