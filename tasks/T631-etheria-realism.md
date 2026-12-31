---
id: T631
title: A more realistic picture of the map of Etheria
status: review
implementer: claude      # session opened by the owner, 2026-12-29
reviewer: claude
branch: claude/T631-etheria-realism
depends_on: [T618, T628]
area: [art, map]
scope: [art/models/world/etheria/**, content/art/ui/etheria-map/**, tasks/T631-*, PROGRESS.md]
validation: [manual]
critics: [critic-ui]
max_attempts: 3
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Choose between v004 (sober) and v005 (vivid) of option D at /game/ui, Map of Etheria, or keep v003
---

## Goal

Owner, 2026-12-29: "I would like to try to make this map a bit more realistic."

## Requirements

1. The same lands, coasts and provinces: `content/world/etheria.json` stays valid.
2. It looks like a real continent, not like a scale model.

## Acceptance checks

- [x] The regions of the provinces lie on the new pictures: sampled land and sea agree in 96 to 98 % of the points (`regions.png`).
- [x] `paint.py` without `--far` gives the same ground, water and foam as before, pixel for pixel.
- [ ] The owner chooses.

## Implementer report

- Why v003 looked like a toy: trees as large as hills, white line on every coast, rivers of one width, hard borders between climates, and our own
  prompt, which asked for "a real miniature landscape built by a master model maker".
- New option `--far` of `paint.py` and `build.py`: no single trees, woods as a cover in the colour of their leaves, mountains at 0.6 of their
  height, climates shared over a wide belt, thinner rivers. Option C v004.
- Option D v004 and v005: that render finished in Tripo Studio as a satellite photograph, three free pictures in all; the first, made from the
  picture v003, kept its toy trees and was thrown away. Prompt: `inside/tripo/prompt-far.txt` in the media folder.
- Open: seen from near both pictures have a faint woven pattern on flat land, from the image model. The page `/world/provinces` keeps v003
  until the owner chooses; then run `provinces.py` with the chosen picture. It projects the regions with the full height of the mountains, which
  the far view lowers: teach it `far_height` first, borders on high mountains lie a few pixels off until then.

## Review

No independent critic ran.
