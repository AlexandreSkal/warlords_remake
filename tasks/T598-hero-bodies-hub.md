---
id: T598
title: A hero has several bodies in the Hub, each with its portraits
status: done
implementer: claude
reviewer: claude
branch: claude/T598-hero-bodies-hub
depends_on: [T595]
area: [hub, art]
scope: [hub/**, content/art/dwarves/style.json, content/AGENTS.md, tasks/T598-hero-bodies-hub.md, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (chat, 2026-12-28): the player chooses one of three bodies for the hero and one of several portraits, so the Hub must
hold more than one version of the same hero, as it does for the bases (T369).

## Requirements

1. `heroBodies` in `content/art/<race>/style.json`: id, name, summary, the art of the body, its portraits. The game can read it later.
2. Each body is art of its own, so steps, versions and approvals do not mix.
3. The art page of a body has a dropdown to the other bodies and shows the portraits of this one. One not made yet cannot be chosen.
4. Other units show nothing of it.

## Acceptance checks

- [x] `hub/test/hero-bodies.test.js` failed before the change (no module) and passes after it.
- [x] `hub/e2e/hero-bodies.spec.js` passes, `building-styles.spec.js` too; all Hub unit tests pass.

## Implementer report

New: `hub/server/hero-bodies.js`, `hub/public/components/hero-bodies.js`. `GET /api/hero-bodies/<race>/<unit>`.
Nothing in the Unreal game reads the list yet. The whole e2e suite was not run, only these two files.

## Review

Self-review by Claude; no independent reviewer ran.
