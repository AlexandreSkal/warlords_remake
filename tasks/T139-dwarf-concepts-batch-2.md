---
id: T139
title: Dwarf Lord, Dwarven Smith and Dwarf Runner character concepts
status: blocked
implementer: claude
reviewer: claude
branch: claude/T139-dwarf-concepts-2
depends_on: [T135]
area: [art]
scope: [content/art/dwarves/dwarf-lord/**, content/art/dwarves/dwarven-smith/**, content/art/dwarves/dwarf-runner/**, art/pipeline/styles/**, PROGRESS.md, tasks/T139-dwarf-concepts-batch-2.md]
validation: [manual]
critics: [game-critic]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Canva AI credits ran out; renew them or choose another image generator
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

- [ ] Three concepts in the main Hub, status review, images served.
- [ ] `node hub/server/art-cli.js validate` reports no problems.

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

## Review
