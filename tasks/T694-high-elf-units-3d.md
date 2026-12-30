---
id: T694
title: High Elves, Wisps without metal, high detail and light models of the units
status: done
implementer: claude
reviewer: owner
branch: claude/T694-high-elf-units-3d
depends_on: [T632, T664]
area: [art]
scope: [content/art/high-elves/**, content/art/shared-parts.json, art/concepts/high-elves/**, art/models/high-elves/**, tasks/T694-*, PROGRESS.md]
validation: [unit, manual]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: none
owner_action: none
---

## Goal

The owner (2026-12-30), after the drawings of T632 and T664 and an estimate of about 28 Tripo models, 1,250 credits: "todos aprovados pode dar
sequencia, apenas o nos wisp e ancient wisp se for ter esse arco metalico ao redor dele faca isso bem fino ou de preferencia nem faca
deixe so com o cristal sobre a cabeca msm pois pode tirar a identidade deles."

## Requirements

1. Wisp and Ancient Wisp drawn again without any metal: glass shell, core, crystal over the head, as in WBC2.
2. High detail models of the units: Tripo HD v3.5, multiview, 2K, PBR, delight, 45 credits each, about 28 runs; pieces that are simple solids
   in Blender, without credits.
3. Light models inside the 6,000 triangles of a unit.
4. Shared parts as in `content/art/shared-parts.json`: the bare horse for the Dragon Knight and the Unicorn, the Dragon of the Dwarves for the Titan.

## Notes

- The Tripo MCP is not connected in this session: the runs go through the page of Tripo Studio in the Orca browser.
- Wyvern and Phoenix: body without wings and one wing apart, as for the Eagle and the Dragon; a side view with lifted wings does not fit a front with open ones.

## Result (2026-12-30)

- 28 Tripo runs, 1,260 credits (balance 20,926 to 19,666), all used. Table of pieces, tasks and triangles, and how each was made:
  `art/models/high-elves/units/README.md`.
- 13 units with high detail and light models in the Hub as `review`; the light set of each is 2,184 to 5,908 of 6,000 triangles.
- Without Tripo: both Wisps, the horses of Unicorn and Dragon Knight (the shared bare horse, new coat), horn, beard and collar, shield and
  sword of the Dragon Knight, standard, spear, wing of the Titan's dragon (the Dragon of the Dwarves, recoloured). The quiver of the Moonguard is the Longbow's.
- Changed against the plan: the Titan's dragon has a body of its own, as its build, straps and crest are not those of the Dragon of the Dwarves.
- Checks: every high and light model looked at side by side; `verify.py` passes for 11 units; the Wisps fail it only for their two
  materials and no relief picture, on purpose (glass). No independent reviewer. Nothing rigged or in the game yet.
- Not in this task: rig, animation, Unreal, buildings and walls.

The owner approved everything, the two redrawn Wisps too, in chat on 2026-12-30: "ta otimo pode seguir".
