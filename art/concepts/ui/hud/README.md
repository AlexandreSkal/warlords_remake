# HUD proposals (T532)

Mock-ups at 1920x1080 over a real capture of the match, not the game itself.

- `v001/<proposal>-<state>.jpg`: a corners, b hero first, c floating strip; states hero, army, citadel, build, spells.
- `v002/`: second round, after the owner chose "hero first": d medallion, e plate with tabs, f commands by the hero;
  states as above plus armory, and `hero-sheet.jpg`, the same in all three.
- `mock.html?p=b&s=build` (round 1) and `mock-v002.html?p=e&s=armory` (round 2) draw one; `render.mjs <round> <folder>` draws all and prints the part of the
  screen each covers and any text that does not fit (set `HUB` to a `hub/` with node_modules).
- `make_assets.py`, then `make_assets_v002.py`, cut `assets/` out of approved art; run from the repository root.

Stand-ins: the hero wears the Dwarf Lord's picture; spell signs, minimap and match numbers are made up.
Costs, stats, mana and command keys are ours. F1-F4 and the Q-Y spell keys are proposals.

Round 2: the hero's level 7, attributes and items are an example; skills follow `hero-skills.json`.
Weapon, shield, armor, helm, boots, necklace and banner are WBC2's kinds of item; gloves, belt and
rings are new, from the layout of Path of Exile 2. No picture comes from that game. In v001 the
Citadel trains infantry, which is wrong: the Armory does (v002 is right).
