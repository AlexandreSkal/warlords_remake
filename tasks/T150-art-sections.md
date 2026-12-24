---
id: T150
title: One concept card, a summary on top, and in-game pictures
status: done
implementer: claude
reviewer: claude
branch: claude/T150-art-sections
depends_on: [T149]
area: [hub, art, docs]
scope: [hub/public/**, hub/server/art.js, hub/e2e/**, hub/test/**, hub/README.md, content/AGENTS.md, content/art/dwarves/dwarf-infantry/**, art/pipeline/README.md, art/pipeline/tools/ue_in_game_shot.py, tasks/T150-art-sections.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-23): the sections of the unit art page are mixed up.
Every proposal for the unit is *the concept*, the T-pose is not a concept, and
the top of the page should sum the unit up.

## Requirements

1. Full unit is a summary: WBC2 original, the concept and the assembled 3D.
   Under the concept, the unit imagined in game; under the 3D, a real shot of
   the assembled unit in the game at 38 degrees.
2. Concept: `concept/character` and every `concept/option-<x>` share one card
   with a dropdown. Axe, helmet and shield stay as they are.
3. The T-pose body leaves Concept and lives in the body card of Views, with its
   versions, approval and genealogy intact.
4. A concept is always two separate pictures: the sheet (front, front 38, back
   38) and the in-game scene (`in-game.*`). Options D, E, F and E1 are split; `concept/character` v004, made from E1, also shows its scene.
5. `model/body` gets a GLB so it opens in the 3D view; the FBX stays recorded.
   From now on every model has a GLB.
6. In-game pictures belong to the concept and to Assembled, not to the parts.
7. Rig and Animation do not change.

## Acceptance checks

- [x] New tests fail before the change and pass after it.
- [x] Checked on the real Dwarf Infantry, wide and narrow.
- [x] `art-cli.js validate` passes.

## Implementer report

- Seen failing first: 10 browser tests and the cover test in `art.test.js`.
- The in-game shot ran in a copy of the T146 Unreal project outside the repo,
  with the T137 dwarf exported and imported there. The other session's project
  was not touched. The dwarf in T134/T143/T146 is still the export before T137.
- `rig/body` v001 and the Skeleton body (`.blend` only) have no GLB; not changed.

## Review

Owner approved the merge of T149 and T150 (2026-12-23). `option-e1` v002 is
T145's; its split is v003. Checked by the implementer only; no independent reviewer ran.
