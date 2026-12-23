---
id: T128
title: Define the concept art standard for Tripo, Blender and Unreal, and pilot it on a Dwarf unit
status: done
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

- [x] Standard cites sources for every rule.
- [x] Pilot inputs and the Tripo result are inspected and the findings
      written down.

## Implementer report

- Research by three agents (Tripo inputs, RTS concept-to-UE5 pipeline,
  version review tools); sources in `art/pipeline/README.md`.
- `art/pipeline/README.md`: stages and versions, concept package, image
  rules, pose, gear, Tripo settings, Blender, UE5, checklist.
- `art/pipeline/pilot-dwarf-infantry.md`: 9 Tripo runs (~310 reference
  credits), task IDs, findings. Inputs and small previews in
  `art/concepts/dwarves/dwarf-infantry/v001/`; GLB/FBX outside git in
  `~/Projects/warlords-media/`.
- `art/pipeline/tools/render_views.py` and `render_clip.py`: Blender
  turnaround stills and MP4 clip previews; both ran on the pilot models.
- Main results: T-pose body without gear and separate gear work; shield
  needs a back view; Smart Mesh P2 quads is the game candidate (16.5k
  tris); Tripo rig `unreal` gives UE5 Mannequin bones; Tripo GLB needs
  meshopt decoding for Blender, FBX opens directly.
- Validation: manual, every model rendered from five angles and inspected.
  No independent reviewer ran (Claude manual session).

## Review

Owner approved the merge on 2026-12-22. Heavy files (GLB, FBX, blend, long videos) stay outside git (owner).
