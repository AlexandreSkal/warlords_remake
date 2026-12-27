# HUD proposals (T532)

Mock-ups at 1920x1080 over a real capture of the match, not the game itself.

- The pictures are in the Hub (`content/art/ui/match-hud/`, T538): options A to C are round 1, D to F round 2, and the design is round 3.
- Round 3 is E as the owner chose it: smaller saved armies, a building shows only its own page (no training from
  anywhere), and the hero sheet changes items at any time, also in battle.
- Round 4 (T548) is round 3 on carved stone: `gothic.css` with `assets/stone/`, `&r=4`. `relief.py` renders the stone in
  Blender from our own dwarf models; its first lines say how. The stone textures are `large_sandstone_blocks_01` and
  `cracked_concrete_wall` of Poly Haven (CC0), 2k: Diffuse and Displacement, saved as `<name>-<map>.jpg`.
- `mock.html?p=b&s=build` (round 1), `mock-v002.html?p=e&s=armory` (round 2) and the same with `&r=3` (round 3) draw one; `render.mjs <round> <folder>` draws all and prints the part of the
  screen each covers and any text that does not fit (set `HUB` to a `hub/` with node_modules).
- `make_assets.py`, then `make_assets_v002.py`, cut `assets/` out of approved art; run from the repository root.

Stand-ins: the hero wears the Dwarf Lord's picture; spell signs, minimap and match numbers are made up.
Costs, stats, mana and command keys are ours. F1-F4 and the Q-Y spell keys are proposals.

Round 2: the hero's level 7, attributes and items are an example; skills follow `hero-skills.json`.
Weapon, shield, armor, helm, boots, necklace and banner are WBC2's kinds of item; gloves, belt and
rings are new, from the layout of Path of Exile 2. No picture comes from that game. In round 1 the
Citadel trains infantry, which is wrong: the Armory does (later rounds are right).
