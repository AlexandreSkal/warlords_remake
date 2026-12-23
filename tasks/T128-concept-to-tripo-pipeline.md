---
id: T128
title: Define the concept art standard for Tripo, Blender and Unreal, and pilot it on a Dwarf unit
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T128-concept-pipeline
depends_on: []
area: [art, docs]
scope: [art/pipeline/**, art/concepts/dwarves/**, tasks/T128-concept-to-tripo-pipeline.md, PROGRESS.md, AGENTS.md]
validation: [manual]
critics: [game-critic]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): before building the Hub concept art section,
research how RTS projects should scope concept art so that the planned flow
concept (2D) -> Tripo3D -> Blender cleanup -> Unreal Engine 5 makes the
fewest errors. Deliver a written standard (what images, poses, views,
backgrounds, gear sheets, Tripo settings, Blender and UE5 handoff) and test
it in Tripo on one Dwarf unit with separate gear (owner allowed spending
Tripo credits).

## Context

- Existing concepts (`art/concepts/undead/*.png`, T121) are 1536x1024 sheets
  with several views and gear on one image; the Skeleton holds the shield in
  front of the body. T127 prepared Forest Tower multi-view inputs.
- Tripo Studio MCP is connected on pc-gamer.
- The engine decision for UE 5.9 is open in T126.

## Scope

`art/pipeline/` (standard, prompt templates, checklists), `art/concepts/dwarves/`
(pilot inputs and results notes). Tripo outputs (GLB/FBX) stay out of git
unless small.

## Requirements

1. Research with sources: Tripo input rules, character pose for generation
   and rigging, separate gear vs segmentation, RTS concept package, Blender
   cleanup, UE5 import, animation video references.
2. Write `art/pipeline/README.md`: the concept package per unit (files,
   names, views, pose, background, size), the gear sheets, the Tripo
   settings, the Blender and UE5 handoff, and a checklist.
3. Pilot: one Dwarf unit body in T-pose plus at least one gear piece,
   generated in Tripo; record task IDs, settings, credits and what failed.

## Acceptance checks

- [ ] Standard cites sources for every rule.
- [ ] Pilot inputs and the Tripo result are inspected and the findings
      written down.

## Implementer report

## Review
