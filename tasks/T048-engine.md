---
id: T048
title: Compare RTS engines for Warlords
status: done
implementer: codex       # set by the active profile
reviewer: codex
branch: codex/T048-engine
depends_on: []
area: [docs]
scope: [tasks/T048-engine.md, PROGRESS.md]
validation: [manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Research engine options and recommend a prototype without committing to an engine.

## Context and scope

The Hub already stores design content in files. Blender is planned. Art direction,
peak army size and multiplayer requirements are still open. Documentation only.

## Requirements and acceptance checks

- [x] Compare general and specialized engines using primary sources.
- [x] Define a repeatable scale test and leave adoption open.

## Implementer report

Start with Godot 4 for a PC prototype if the priority is iterating on heroes,
spells and economy with custom rules. Keep simulation on a fixed tick separate
from rendering and load a small sample of original content from files.
The [MIT license](https://godotengine.org/license/) permits commercial use
with attribution. [Blender import](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html)
uses glTF. Budget for group movement and formation logic. Stagger
[path requests](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_optimizing_performance.html)
to avoid spikes when many units receive orders together.

If thousands of units and synchronized multiplayer are launch requirements,
try [Recoil](https://recoilengine.org/) first. Its [Lua simulation](https://recoilengine.org/docs/guides/getting-started/widgets-and-gadgets/)
already distributes commands among players. Test how easily hero progression
fits its simulation. Its scale claim is from the engine team.
[Unity ECS](https://unity.com/blog/engine-platform/on-dots-entity-component-system)
is a third option for a team comfortable with C# and batch processing.
It still requires designing RTS movement and networking.

On pc-gamer, replay identical orders with 100, 500 and 1,000 units crossing
a narrow bridge, then fighting under an area spell. Run three times per size
in release builds at 1080p. Record p95 frame and simulation times, stuck units
and order latency. Proposed target at the intended army size is p95 below
16.7 ms per frame and no persistent jams. Check simulation separately with
rendering disabled. No local benchmarks have been run.

## Review

Independent read-only Codex architecture review passed. No blockers.
