---
id: T174
title: Make the Hub light: previews, cache and compression
status: done
implementer: claude
reviewer: claude
branch: claude/T174-hub-fast-mobile-flow
depends_on: []
area: [hub]
scope: [hub/**]
validation: [unit, e2e]
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:
owner_action:
---

## Goal

Owner (2026-12-23): the Hub is slow with many images and 3D models. Keep what
was loaded in the phone or notebook, and load only what the page needs.

## Context

Measured at 390 px before the change, the same on every visit: Dwarf Infantry
with its sections open 42.8 MB, genealogy 37.7 MB, race page 9.5 MB. Concept
pictures are PNGs of about 2 MB, GLBs go up to 33 MB, nothing is cached or
compressed. The code is Node and plain browser modules, which is not the cost,
so the technology stays. A service worker needs HTTPS and the Hub is plain HTTP
on the LAN, so the browser HTTP cache does the work.

## Requirements

1. Cards load small WebP pictures and video posters; the original opens large.
2. 3D opens a light copy first; the original is one tap away.
3. Files the browser has are not sent again. Text is compressed.
4. Originals are never changed. Without the preview tools the Hub still works.

## Acceptance checks

- [x] Tests that failed before the change and pass after it.
- [x] The same pages measured again.

## Implementer report

Same pages at 390 px, first visit and next visit: Dwarf Infantry with its
sections open 42.8 MB to 1.29 MB, then 0.01 MB; genealogy 37.7 to 0.59 MB; race
page 9.5 to 0.36 MB. The 33 MB body model opens from 2.1 MB and the 18 MB rig
from 0.37 MB; side by side they look the same. All light copies take 52 MB.

New packages: sharp, gltf-transform (core, extensions, functions), meshoptimizer.

## Review

Self-review by Claude; no independent reviewer ran.
