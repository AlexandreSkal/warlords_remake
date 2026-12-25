---
id: T362
title: Three options of the Dwarf Armory
status: review
implementer: claude
reviewer: claude
branch: claude/T362-armory-options
depends_on: [T233]
area: [art]
scope: [content/art/dwarves/armory/**, art/concepts/dwarves/armory/**, tasks/T362-armory-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick or comment one of the three options of the Armory (VA01, VB01, VC01) in the Hub.
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Dwarf Armory (BAAR)
with the fixed roles of T233: Fiel, Nosso estilo and Moderna. Level 1, with room to grow.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Barro e Caveiras | soft_fail: all 19 parts there; pillars spread less than in WBC2, steps and skirt joints faint, clay a little darker |
| `option-b` | VB01 | Nosso estilo: Granito e Barro | pass; worn steps read as a slab from above |
| `option-c` | VC01 | Moderna: Elmo de Guerra | pass |

- **Rendered, not drawn.** Codex refused pictures (429, until 2026-12-25 19:06) and Antigravity is
  out until 2026-12-31. As with the Tower (T340) and the mines, the options are Blender solids:
  `art/concepts/dwarves/armory/solid/` (`render_all.sh`). `make_option.sh` can draw them later;
  its prompts have not been tried.
- Recommended: B. Its two materials follow the two tones of the original and join the granite of
  the Citadel with the clay of the approved Tower; the blue hoop shows the owner from every side.
- B changed: granite foot, plated domes, blue hoop instead of the pale rim, anvil knockers
  instead of skulls (the race style forbids skulls), axes among the spears.
- C changed: ribbed dome over a smoke slit, split stone, eight-sided turrets, stepped
  buttresses, plate portal, barred door with helmets, shields, four banners.
- Size: 12 m high, 11.6 m across, in its 6 x 6 cells (12 m). The cells leave the corners free,
  and the racks and steps reach into them or to the edge: units may walk through the racks.
- WBC2 gives the Armory no levels.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
