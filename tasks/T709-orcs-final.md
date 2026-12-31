---
id: T709
title: "Orcs: the last look in the game"
status: in-progress
implementer: claude
reviewer: claude (subagent art-reviewer, for base and army)
branch: claude/T709-orcs-final
depends_on: [T665, T666, T667, T668, T669, T670, T675, T678, T684, T685, T689, T690, T691, T692, T693]
area: [gameplay, art, data]
scope: [unreal/WarlordsSpike/Source/WarlordsSpike/Game/Tests/WarOrcsTest.cpp, unreal/scripts/ue/import_voices.py, unreal/NOTES.md, content/ui/pictures/**, content/art/orcs/**, content/art/unreal-units.json, art/concepts/ui/card-style/**, tasks/T709-*, PROGRESS.md]
validation: [unit, manual]
critics: [art-reviewer]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action:
---

## Goal

Part `final` of "Do the whole race" (owner, Hub, 2026-12-30): play `?Race=orcs`, see that everything is there by button and by key with its own art,
voice, card and effects, run the audit and `validate`, mend what is small, and show a base and an army to the reviewer. What is large is listed only.

## Acceptance checks

- [ ] A button and a key end in the building, unit, research and level itself: `Orcs.Whole`.
- [ ] Each building and unit has its card, model, voice and sound of a blow: `Orcs.Looks`, seen failing first.
- [ ] Audit and `art-cli.js validate` without problems.
- [ ] Base and army seen by `art-reviewer`.
