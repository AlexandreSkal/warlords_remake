---
id: T176
title: Run the art flow from the Hub buttons
status: done
implementer: claude
reviewer: claude
branch: claude/T174-hub-fast-mobile-flow
depends_on: [T174, T175]
area: [hub]
scope: [hub/**, agents/profiles/claude-manual.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): with only the Hub on the phone, start and follow the whole
flow of any unit of any race, from concept to animation. The Hub buttons send
the prompts to Claude Code: three concepts, pick one or ask for others, views,
3D, rig, animation.

## Context

- `orca agent launch` opens a Claude chat with the owner's account and works
  from the environment of the Hub service. The chat shows in Orca on the phone.
  The plain `claude` login of this user is empty, so the Hub does not run it.
- This changes the rule of 2026-12-15 (nothing starts Claude): a press of a Hub
  button by the owner may. Nothing else may, and no run starts another.
- The Hub has no sign-in and an agent can do anything on this PC, so only a
  device the owner paired may start runs.

## Requirements

1. One button per stage, with the prompt built by the server. Each run stops
   where the owner decides.
2. "Not good" takes a note and asks for new versions.
3. The Hub shows what is running, what needs the owner and what finished.
4. One run per unit at a time, and a limit in total.
5. Device pairing; no token is kept in a file, only its hash.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] A real launch through Orca with a bare environment (trivial prompt).
- [ ] A real art stage started from the Hub: left for the owner's first press.

## Report

`hub/README.md`, "Flow", explains use and pairing. Tests: `hub/test/runs.test.js` and
`hub/e2e/flow.spec.js`, with a fake Orca, cover pairing, start, answer, other concepts,
choose, approve and a request on a card.

No independent reviewer ran; the critics were used as checklists.
