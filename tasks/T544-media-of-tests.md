---
id: T544
title: The Citadel's 3D files are back, and no Hub test moves the real media folder
status: complete
implementer: claude
reviewer: claude
branch: claude/T544-media-of-tests
depends_on: []
area: [hub]
scope: [hub/server/**, hub/test/building-styles.test.js, hub/README.md, PROGRESS.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 0
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

The owner (2026-12-27) asked to restore the model of the clay Citadel (`dwarves/citadel-wbc2`), which was only in the
`.trash/` of the media folder.

## Cause

A test of `building-styles.test.js` deletes a made-up `citadel-wbc2` by the CLI, with its own content folder but no media
folder. The CLI then used the real one, so every run of the Hub tests moved the real Citadel to the trash.

## Requirements

1. All media files of its manifest are back, equal by checksum. The trash keeps its copies.
2. Without `HUB_ART_MEDIA_DIR` the media folder is the one beside the content in use, not the one beside the code.

## Acceptance checks

- [x] 41 files (573 MB) restored, checksums equal; no other unit misses a media file
- [x] New test failed before the fix; `node --test` 332 pass; art e2e 46 pass; the 41 files still there after them
- [x] The picture of the Citadel is made from the restored model

## Review

Worktrees made before this task still have the old test: running it there moves the Citadel again, until they merge `main`.
Not reviewed by an independent critic.
