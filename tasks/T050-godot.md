---
id: T050
title: Bootstrap the Godot 4 desktop project
status: done
implementer: codex
reviewer: codex
branch: codex/T050-godot
depends_on: []
area: [infra]
scope: [game/**, .gitignore, AGENTS.md]
validation: [manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Create a minimal 3D entry scene on pc-gamer.

## Context

Godot 4 prototype, Phase 1. See content/knowledge/simulation-architecture.md.
Player controls, combat and networking are deferred.

## Scope

game/**, .gitignore, AGENTS.md

## Requirements

1. Pin a stable Godot 4 build and record reproducible Linux setup, import and run commands. Document the game directory. Ignore caches and native build products while retaining source metadata.
2. Follow home-repo-tdd for behavior changes. Record commands and results for independent review.

## Acceptance checks

- [x] A fresh checkout imports and exits headlessly without errors.
- [x] The desktop scene opens and closes cleanly with no generated files in git status.

## Implementer report

game/smoke.sh failed with Missing Godot project, then imported and launched cleanly. Desktop on DISPLAY=:0 used Radeon OpenGL and exited after five frames. Generated cache ignored.

## Review

Independent read-only Codex review approved. Coordinator verified acceptance checks.
