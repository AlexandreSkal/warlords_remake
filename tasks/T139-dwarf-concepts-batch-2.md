---
id: T139
title: Dwarf Lord, Dwarven Smith and Dwarf Runner character concepts
status: done
implementer: codex
reviewer: codex
branch: claude/T139-dwarf-concepts-2
depends_on: [T135]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, content/art/dwarves/dwarven-smith/**, content/art/dwarves/dwarf-runner/**, art/pipeline/styles/**, PROGRESS.md, tasks/T139-dwarf-concepts-batch-2.md]
validation: [manual]
critics: [game-critic]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Second batch of Dwarf `concept/character` images, with the method and the
approved style guide of T135. They go to the main Hub in review; the owner
decides there and the work goes on (owner, 2026-12-22).

## Requirements

1. One `character-front` per unit, following the image rules in
   `art/pipeline/README.md` and `art/pipeline/styles/dwarves.md`.
2. Prompt, provider, references and an honest verdict in each manifest.

## Acceptance checks

- [x] Three concepts in the main Hub, status review, images served.
- [x] `node hub/server/art-cli.js validate` reports no problems.

## Handoff to Codex (owner, 2026-12-22)

Continue on the same branch and worktree. Canva has no credits left, so use
Codex's own image generation. Attach the reference images; do not work from
text alone.

1. Dwarf Runner v001: silhouette from
   `reverse-engineering/extracted/reference-sheets/dwarves/dwarf-runner-portrait.png`
   (primary checkout), style from `content/art/dwarves/dwarf-crossbow/concept/character/v002/`,
   design from `art/pipeline/styles/dwarves.md`. Catalog id `adsx`.
2. Dwarven Smith v002: full resolution redo of the design in v001 (200 px
   preview), keeping it as close as possible.
3. 2048 px PNG, white background, subject 70-90 % of the frame. Compare side
   by side with the other Dwarves; a style mismatch is `soft_fail`, not pass.
4. Add with `art-cli.js` and leave in review; never approve for the owner.

If no image generation is available, or no reference can be attached, do not
draw a substitute with code: set `status: blocked`, `waiting_on: owner` and
say which of the two is missing.

## Implementer report

- Dwarf Lord v001: pass, full resolution, in the Hub.
- Dwarven Smith v001: design good, but only the 200 px preview is stored.
  The full image (1264 px) is Canva media `MAHegorxddg`; upscale it and add
  it as v002.
- Dwarf Runner: not generated. Three requests returned no job; the upscale
  request then reported "Not enough AI credits". References already
  uploaded: portrait `MAHegoc2JE0`, style anchor `MAHegjSnCWc`.

Next, once a generator is available: Smith v002, Runner v001, then Titan,
Griffon, Ballista and Battering Ram, each with its own flow.

### Codex continuation (2026-12-23)

- Before: missing Runner and 200 px Smith. Added character-front.png and art.json entries for Runner v001 and Smith v002 with attached references. No code changes.
- Compared with Crossbow and Lord. Both resized to 2048 square with white margins and about 83% fill. Smith soft_fail preserves the preview’s extra blue sash. Both await owner review.
- Art validation: 8 units, no problems. Hub: 183 unit and 151 browser tests passed. Content validation: no errors, unrecognised art file warnings.

## Review

Reviewer (Codex): approve. Detached checks passed (183 unit, 154 browser twice, content and art validation, encoding). Main Hub served all three PNGs byte-for-byte in review.
