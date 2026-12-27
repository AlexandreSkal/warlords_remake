---
id: T551
title: Every civilization has its own backgrounds of the match panels
status: review
implementer: claude
reviewer: codex
branch: claude/T551-race-panel-art
depends_on: [T548]
area: [hub, art, ui]
scope: [hub/**, content/art/dwarves/hud-panels/**, content/art/ui/match-hud/**, art/concepts/ui/hud/**, art/pipeline/README.md, AGENTS.md, PROGRESS.md, tasks/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the panel backgrounds of the Dwarves in the Hub (Game, UI, Panel backgrounds) and approve them or say what to change
---

## Goal

The owner (2026-12-27), about VE03 of T548:

- one part was not liked and needs another idea. The picture they pointed at did not arrive; the rows of small carved
  dwarves were taken as that part, because the sun and the gate were praised in the same message;
- the pictures are darker, so that the words and above all the numbers of the hero come first;
- the backgrounds are a step of our art, one set for each civilization. Later the player may choose; not now.

## What was done

- A gate with the sun replaces the small figures in the title, the description, the hero and the army panel.
- Art of kind `screen` in a race (`<race>/hud-panels`) has the flow of a screen with orders of its own, a list in
  `/game/ui` with a start button for each civilization, and a link on the page of the race.
- `panels-<race>.css` and `assets/panels/<race>/`, so that another civilization needs no change in the mock-up.

## Next, after the approval

The run "Build it in Unreal" of `dwarves/hud-panels` brings them to the match, by the civilization of the player. The hero
sheet of the game is 860x772 (T543): render `sheet` at that size.

## Checks

- Tests written first and seen failing: `runs.test.js`, `race-style.test.js`, `e2e/race-panels.spec.js`.
- `render.mjs 4`: no text spills; the battlefield covered is the same as in T548.
- No independent reviewer ran.
