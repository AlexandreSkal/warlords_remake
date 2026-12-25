---
id: T415
title: Three options of the Dwarf Foundry, Original (WBC2)
status: review
implementer: claude
reviewer: claude
branch: claude/T415-foundry-options
depends_on: [T233, T369]
area: [art]
scope: [content/art/dwarves/foundry/**, art/concepts/dwarves/foundry/**, tasks/T415-foundry-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: pick one of the three options in the Hub
---

## Goal

Owner request from the Hub Flow (2026-12-25): three versions of the WBC2 Dwarf Foundry (BPFO)
with the fixed roles of T233: Fiel, Nosso estilo and Moderna, in the building style `wbc2`.
Level 1, with room to grow.

## Acceptance checks

- [x] Scale guide from plain blocks in the game camera (`scale/blockout.py`), used by every option.
- [x] `wbc2-details.md` lists every visible part; the prompts say what to do with each.
- [x] `concept/option-a`, `-b`, `-c`, each with `sheet.png`, `in-game.png` and a
      title that starts with its role, checked against the list, in review.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA01 | Fiel: Forno, Roda e Serra | soft_fail: all 24 parts there; teeth are curved claws, about eleven arch blocks instead of seven, rolls paler |
| `option-b` | VB01 | Nosso estilo: Ferro e Carvalho | pass; paddles read as thick beams, the hoop is a plate joined to the hub |
| `option-c` | VC01 | Moderna: Forja Viva | pass; three holes in the blade, seven smiths |

- Drawn by Codex (`make_option.sh`); its image quota was back. In A and B the smiths came out too
  large and only they were drawn again (`smiths-prompt.txt`), which also shifted the building a little.
- Turned as WBC2 shows it: the Foundry has no door side, and only so does it fit its 7 x 6 cells.
- B changed, for the style: windows and clay of the Armory, blue arch like its door frame, dark oak with
  iron shoes, fewer and larger teeth and rivets for the game camera.
- C changed, to make the machine work: raised lid with smoke and furnace light, dome in shells,
  ribs, clamps, spokes, a log under the saw, blue inner frame of the arch.
- Recommended: A. The owner chose Fiel for the Armory, and A keeps the wheel lightest.
- Open: the pictures are 2172 and 1672 wide, enough to choose, below the 2048 squares Tripo wants.

## Review

Self-review by Claude, picture by picture against `wbc2-details.md`; no independent reviewer ran.
