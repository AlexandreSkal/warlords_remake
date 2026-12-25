---
id: T339
title: Dwarf Tower, second round of the three options
status: in-progress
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

- [ ] VA01 compared with the enlarged original; lost details written down and corrected.
- [ ] Scale guide corrected, and given to every option.
- [ ] `concept/option-a`, `-b`, `-c` v002, each with `sheet.png` and `in-game.png`,
      checked against the list, in review.
- [ ] `node hub/server/art-cli.js validate` reports no problems.
