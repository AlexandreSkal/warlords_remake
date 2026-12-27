---
id: T531
title: The effects (VFX) of a unit have a flow of their own beside the art flow
status: review
implementer: claude
reviewer: claude
branch: claude/T531-vfx-flow
depends_on: [T176, T267, T280]
area: [hub, docs]
scope: [hub/**, content/effects/library.json, art/pipeline/README.md, AGENTS.md, PROGRESS.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on: owner
owner_action: Open the Dragon or the Mortar in the Hub, look at "VFX" in the Flow, and make or link an effect
---

## Goal

The owner (2026-12-27): there is no place in the Hub to work on the special effects of a unit. The voice and the effects should
run in parallel to the stages, at any time. For the effects: have a new one made, or pick one that exists and have it linked to the
unit. When the unit is in Unreal already, its pictures and the film of the attack are made again.

## Decisions

- A new art stage `vfx` with two slots: `vfx/concept` (how the effect looks) and `vfx/attack` (the effect in Unreal, up close).
- The VFX track has two stages, Concept and Unreal. It never holds back the stages of the unit.
- `units` of an effect in `content/effects/library.json` says who uses it; the run changes it.
- Making a concept may go beside another run on the same unit. The Unreal part goes alone: both write `model/assembled`.
- The Unreal part ends with a new `vfx/attack` and a new `model/assembled`. One approval of the owner covers both.
- For every unit and building with art. Nothing asks for it: one without an effect just shows the button.

## Acceptance checks

- [x] Stages in one row, Voice and VFX in a row of their own under it
- [x] "Create a new effect" and "Use this effect" start a run with the right orders
- [x] The Unreal part waits until the unit is in Unreal
- [x] The owner approves the concept, then the effect with the new film of the unit
- [x] The Effects page says who uses each effect
- [x] Hub unit and e2e tests

## Implementer report

- `hub/server/vfx.js` (state and orders), `runs.js` (two tracks, who may run beside whom), `art-flow.js` (shared "How to work").
- Screen: `flow-panel.js`, `runs.js`, `flow.js`, `art-unit.js`, `effects.js`.
- `library.json` now says who uses the four effects of attacks: fireball (Runelord), stone (Catapult, Mortar), breath (Dragon),
  arrows (Ballista, Crossbow, Tower), read from `missile-flight.json` and the damage types.
- No effect was changed in Unreal and no run was started. In Unreal the look follows the kind of missile, which also sets
  rules; the first run that needs another look with the same rules has to add a choice by unit. The orders say so.

Validation: 324 Hub unit tests; the new ones failed first. E2e: 220 of 221. `flow-levels.spec.js:29` fails on `main` too when it
runs after `flow-building` in one worker (both make an "Eyrie"); alone it passes on both. Seen on the Dragon, the Mortar (phone
width) and the Flow page with the real content.

## Review

Self-review by Claude; no independent reviewer ran.
