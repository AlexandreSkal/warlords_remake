---
id: T538
title: The screens of the game have a flow in the Hub, first the match HUD
status: review
implementer: claude
reviewer: codex
branch: claude/T538-ui-flow
depends_on: [T532]
area: [hub, art]
scope: [hub/**, content/art/ui/**, content/art/screen-standard.json, art/concepts/ui/**, art/pipeline/README.md, AGENTS.md, PROGRESS.md, tasks/**]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the design of the Match HUD in the Hub (UI, Match HUD) and approve it or say what to change
---

## Goal

The owner (2026-12-27) wants a UI section in the Hub like the art of units: versions, options beside
each other and approval, with one design chosen now and more options possible later.

## Decisions of the owner

- Option E of T532, with smaller pictures of the saved armies.
- Troops are trained only at their building, so that going to the base keeps its value.
- The hero sheet opens at any time and everything in it works at any time, also during a battle:
  an item may give a resource the player needs. For the later task that brings items to the game.

## Acceptance checks

- [x] A screen is art of kind `screen`, with four steps: options, design, Unreal, check in the game.
- [x] Its page shows all options side by side; another can be asked for, or take the place of the design, at any time.
- [x] The UI page lists the screens and creates one; the lists of units leave them out.
- [ ] The owner approves the design.

## Implementer report

Match HUD has options A to F and the design (VE02), in review: covers 13.0% with nothing open, 25.4% with Build.
No code of the Unreal game changed. Items, gloves, belt and rings are only in the design.

## Review

No independent critic ran.
