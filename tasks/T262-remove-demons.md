---
id: T262
title: Remove the empty Demons race
status: done
implementer: claude
reviewer: claude
branch: claude/T262-remove-demons
depends_on: []
area: [data, hub]
scope: [content/races/demons/**, hub/test/files.test.js]
validation: [unit]
critics: []
max_attempts: 2
attempts: 1
---

## Goal

The Hub lists one Daemons race. "Demons" was a sample from the first Hub
commit, with no units, art or links; the owner approved removing it
(2026-12-24).

## Acceptance checks

- [x] The seed content test fails while `races/demons` exists and passes after.
- [x] Nothing in `content/`, the Hub or Unreal links to `demons`.

## Implementer report

Removed `content/races/demons/race.json`. `hub/test/files.test.js` now checks
that the race is not there. `daemons` was not touched. The `demons` in
`hub/test/schema-v2.test.js` is a made-up fixture and stays.

## Review

Hub unit tests pass (272).
