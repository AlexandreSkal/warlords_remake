---
id: T053
title: Create interchangeable 3D placeholders
status: done
implementer: codex
reviewer: codex
branch: codex/T053-placeholders
depends_on: [T050]
area: [art]
scope: [game/visuals/**]
validation: [manual]
critics: [critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Provide original primitive meshes for a unit and building on a simple terrain preview.

## Context

Godot 4 prototype, Phase 1. See content/knowledge/simulation-architecture.md.
Player controls, combat and networking are deferred.

## Scope

game/visuals/**

## Requirements

1. Use a fixed elevated camera, lighting and a common ground pivot. Consult locally supplied WBC2 sprites for scale and readability only. Record available reference IDs or absence. Keep reference files outside the project build and git.
2. Follow home-repo-tdd for behavior changes. Record commands and results for independent review.

## Acceptance checks

- [x] Inspect the preview at 1080p. Both types are distinguishable and grounded.
- [x] Preview runs without extracted data. Swapping a mesh requires no simulation changes.

## Implementer report

godot --headless --path game --script visuals/preview_test.gd failed on missing scene then passed. Inspected 1080p capture with -- --capture. Local icon references AAAR and BACA informed silhouette scale only. Primitive models share a ground pivot and have no simulation dependencies.

## Review

Independent read-only Codex review approved. Coordinator verified acceptance checks.
