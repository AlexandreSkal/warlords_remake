---
id: T339
title: Dwarf Tower, second round of the three options
status: review
implementer: claude
reviewer: claude
branch: claude/T339-tower-dwarf-redo
depends_on: [T294]
area: [art]
scope: [content/art/dwarves/tower-dwarf/**, art/concepts/dwarves/tower-dwarf/**, tasks/T339-tower-dwarf-redo.md, tasks/T294-tower-dwarf-options.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Pick one of the new options of the Dwarf Tower in the Hub (VA02, VB02 or VC02)
---

## Goal

Owner request from the Hub (2026-12-25): the options of T294 (VA01, VB01, VC01) were not
accepted. New versions with the same three roles. Owner's note: "gere uma torre com um
concept mais proximo do v02 ou v06 da cidatel", that is the Citadel concepts VA02 (ochre
clay, pale stone frames, riveted blue ring) and VA06 (granite, iron domes, slate).

## Acceptance checks

- [x] VA01 compared with the enlarged original; lost details written down and corrected.
- [x] Scale guide corrected, and given to every option.
- [x] `concept/option-a`, `-b`, `-c` v002, each with `sheet.png` and `in-game.png`,
      checked against the list, in review.
- [ ] `in-game.png` drawn by the image tool (now a montage, see the report).
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Implementer report

| Slot | Code | Title | Check against the list |
|---|---|---|---|
| `option-a` | VA02 | Fiel: Barro da Citadel | soft_fail: all parts there, blue bands a fifth too thin and riveted |
| `option-b` | VB02 | Nosso estilo: Granito da Citadel | pass; foot stones smaller than asked |
| `option-c` | VC02 | Moderna: Posto Avançado | pass; foot about 4.6 m wide |

- Lost in VA01 and corrected: broad dense posts, small blocks, one family of warm browns.
- B changed: granite, ribbed dome, stone blocks, bands of clamped blue cloth, as in the
  Citadel VA06; a small door was added because the tower holds four units.
- C changed: also slate skirts, shooting holes, stair turret with door, boulder foot.
- Recommended: B.
- `in-game.png` is a montage (`round-2/montage.py`): Codex reached its image limit after
  the three sheets (until 2026-12-25 19:05) and Antigravity is out until 2026-12-31.
  `round-2/make_option.sh` can draw them later; the final concept needs a drawn one.

## Review

Self-review by Claude against `wbc2-details.md`; no independent reviewer ran.
