---
id: T129
title: Hub art pipeline per unit with concept, gear, 3D and animation versions
status: todo
implementer: claude
reviewer: claude
branch: claude/T129-hub-art-versions
depends_on: [T128]
area: [hub]
scope: [hub/**, content/races/**/art/**, content/AGENTS.md, tasks/T129-hub-art-versions.md, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): a Hub section where the owner adds concept art
per unit: the character in T-pose and each gear piece in its own file
(e.g. Skeleton: body, helmet, shield, sword). The unit page gets an art
pipeline: concept, gear, 3D model, animation videos (walk, attack, death...).
Each slot shows the approved version; the owner can request a new version,
see older ones and compare them side by side, from the first concept to the
current state.

## Context

- Unit pages already have a Model panel (`hub/public/components/model-panel.js`).
- Content is file based (`content/`), edited safely by the Hub (T099).
- The data model follows the standard in T128.

## Scope

Hub server and pages, per-unit art manifests under content.

## Requirements

To be detailed after T128 (stages, slots, statuses, upload, request,
compare, storage of large files).

## Acceptance checks

- [ ] Tests first for the manifest validation and the routes.
- [ ] e2e: view approved version, open history, compare two versions,
      upload a new version, approve it, request a new one.

## Implementer report

## Review
