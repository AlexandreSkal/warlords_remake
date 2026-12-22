---
id: T124
title: Model the V3 Skeleton in Blender
status: done
implementer: codex
reviewer: codex
branch: codex/T124-skeleton-model
depends_on: []
area: [art]
scope: [art/models/undead/**, AGENTS.md, AGENTS.md, PROGRESS.md]
validation: [manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Build an editable Blender model of the T123 Skeleton.

## Context

Use the V3 turnaround. Physical scale is provisional.

## Scope

Blender asset, render previews and handoff documentation.

## Requirements

Model the skeleton, kettle helmet, sword and Swiss shield separately.

## Acceptance checks

- [x] Reopen the blend, verify editable parts, inspect renders against the concept.

## Implementer report

The asset check first failed with Missing Blender asset. Blender 5.3.1 reopened the saved file and verified four editable mesh collections with materials. Inspected all four Cycles views. Static modeling asset at provisional 1.80 m scale.

## Review

Independent Codex visual review approved the silhouette, equipment and materials.
