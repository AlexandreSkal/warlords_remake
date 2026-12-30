---
id: T645
title: Mark what characters and buildings share, in the whole game
status: done
implementer: claude
reviewer: owner
branch: claude/T645-shared-parts
depends_on: []
area: [art, hub, docs]
scope: [content/art/shared-parts.json, hub/server/**, hub/public/**, hub/test/shared-parts.test.js, hub/e2e/shared-parts.spec.js, hub/README.md, art/pipeline/README.md, content/AGENTS.md, AGENTS.md, tasks/T645-*, PROGRESS.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner, 2026-12-29 (chat): "Uma coisa que quero que tentei manter a coerencia e reuso sao de unidades comuns entao por exemplo no
barbaro a Gente esta finalizando o cavalo deles. E um cavalo sem armadura so o cavalo msm. Mas outras civilization usam cavalo tbm
entao me parece Fazer mais sentido usar o mesmo cavalo e so adicionar seus adornos nele. Entao Tenha esse cuidado ao marcar Tudo
que pode ser reutilizado entre personagens verification isso no jogo inteiro".

## Context

- Looked at: the 144 WBC2 unit sheets and the 192 building pictures (`reverse-engineering/extracted/`), `races` in
  `content/balance/units/`, the tech tree, and our own approved views and models of horses, wings, wheels and bodies.
- Before this task nothing recorded sharing across civilizations. The skeleton of two legs was shared, and the three mages.

## Implementer report

- `content/art/shared-parts.json`: 39 groups with 150 entries, each with its base, the way it shares (same mesh, one part, bones
  and clips) and what stays its own. 24 units that several civilizations have are read from the balance; 45 units keep a model of
  their own. Buildings: Eyrie (all twelve), three kinds of walls, Mortar, four temples, towers, trees and ranges of the Elves.
- Told where work starts: `art-cli.js step` prints `REUSE` lines, the art page shows them in "Art steps", the Flow prompts carry
  them (concept, views, model, rig, animation). Page `/production/shared-parts`, in the menu under Art.
- Rules: "Shared parts" in `art/pipeline/README.md`, a rule in `AGENTS.md`, the file format in `content/AGENTS.md`.
- **Found: horses were not shared.** T607 made a Tripo horse for each of Mercenary, Knight, Knight Lord and Pegasus, and T635 one
  each for the Barbarian Rider and Titan: six. Skeleton and gaits are shared already (`art/models/humans/kit/horse.py`,
  `ride_clips.py`). The horse of the Barbarian Rider has saddle, reins and cloth fused to it; the one of the Titan is bare.
  Open for the owner, written in the group: the Titan's horse as the one base from now on, and whether the six are made again.
- Likewise Knight and Knight Lord got two bodies for one man in plate. Nothing was changed in any model here.
- The groups of races without art yet (Elves, Orcs, Undead, Daemons, Dark Dwarves) come from the WBC2 pictures only: a proposal
  to check when their concepts are drawn.
- Tests: `hub/test/shared-parts.test.js` failed first (no module), then 7 pass; `node --test` 391 pass; Playwright 238 pass (the menu test of art-compare now lists the new link).
- No independent reviewer ran.

## Review

Owner, 2026-12-29 (chat), after seeing the six horses side by side: "Pode manter esses cavalos. Se alguma outra tava precisar a Gente ua um
desses como referencia mas esses tao bons". The six stay; a new horse starts from the nearest of them. Written in the group `horse`.
The two bodies of Knight and Knight Lord stay as well; nothing is made again.
