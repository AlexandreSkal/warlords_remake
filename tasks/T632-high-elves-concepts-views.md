---
id: T632
title: High Elves, concepts, T-poses, views and buildings
status: done
implementer: claude
reviewer: owner
branch: claude/T632-high-elves-concepts-views
depends_on: [T602, T626, T627]
area: [art]
scope: [content/art/high-elves/**, art/concepts/high-elves/**, tasks/T632-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

Owner, 2026-12-29 (chat): concepts, T-pose and views of the High Elves (race chosen by the owner when asked), the buildings as well, drawn
on the page of Tripo Studio as in T627 and T630; check that the tech tree is done. When the owner has approved T-poses and views, the 3D
models start. No 3D in this task.

## Context

- Units: Longbow, Moonguard (general, converts), Mystic, Iceguard, Dragon Knight, Titan, High Elf Hero (converts, has a standard), Wyvern,
  Unicorn, Wisp, Ancient Wisp, Scorpion, Phoenix (converts). The Pegasus has its concept (`humans/pegasus`).
- Buildings: White Tower (`bke0`), Tree of Gold, Healer, Shooting Range, Merchant, Dragon Shrine, Tower of the Moon, Dragonstone, Tower.
  The Eyrie exists (`dwarves/eyrie`). Walls and Rampart are left out.
- One option each, `option-a` (Fiel), as in T627. Everything goes to the Hub as review: the agent approves nothing here.
- Only free pictures (cost 0), one at a time; other sessions use the same account, so each job is found by its tag `T632`.

## Checked

- Tech tree: 33 of 33 upgrade cards of the High Elves have a picture (`upgrade-cli.js list high-elves`), all 12 races 365 of 365.
- Owner, 2026-12-29 (chat): the first seven and the base prompt approved ("Aprovo todos"); go on with the rest.

## Report (claude, 2026-12-29)

- 13 units and 9 buildings of the High Elves are in the Hub (`content/art/high-elves/<id>`): `concept/option-a` and `concept/character`
  (sheet and a scene of the game), T-pose or neutral pose with views, loose gear each in its own slot, four sides of every building.
- Approved by the owner: High Elf Hero, Longbow, Iceguard, Wyvern, Tree of Gold, Healer, Merchant, the base prompt. In review: the other 15.
- Drawn on the page of Tripo Studio with free pictures; no credits. Prompts and scripts: `art/concepts/high-elves/` (`write_*.py` write
  the prompts, `cut.py` cuts, `publish.py` adds as review). Drawings: `~/Projects/warlords-media/high-elves-concepts/`; `-1` and `-2` are refused.
- Shared parts (T645): the horse of the Dragon Knight has mask, mail, saddle and cloth apart (`horse-mask`, `horse-mail`, `saddle`,
  `horse-cloth`), the Unicorn `horn`, `collar` and `beard`, all for the one bare horse. The views of the dressed animals show how it looks.
- Known faults: the views of the Scorpion show seven bolts in a row, the generator cannot count them; the model gets four rows of six, as on
  the sheet. Its back view is mirrored by us, so that the lever is on the right side. The crescent on the back of the standard of the
  Hero was mended with the one of the front. Several scenes of battle are darker than asked.
- Not done: construction stages, levels 2 to 5 of the White Tower, walls and rampart, all 3D.
- Tests: art tests of the Hub and `art-cli.js validate`. No independent reviewer ran.

Approved by the owner on 2026-12-30 (chat): "todos aprovados pode dar sequencia". Only the Wisp and the Ancient Wisp are drawn again,
without the metal bands round them, in the task of the 3D models.
