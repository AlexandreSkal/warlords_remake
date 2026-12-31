---
id: T711
title: Measure Hub performance
status: review            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T711-hub-performance
depends_on: []
area: [hub]             # hub | simulation | gameplay | data | art | infra | docs
scope: [tasks/T711-hub-performance.md]  # globs this task may edit; used for the overlap check
validation: [manual]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Measure live Hub page timings, transfers and resource use. Identify bottlenecks without changing runtime code.

## Measurements

2026-12-31, live localhost:5173, headless Playwright Chromium. Fresh context per route, two navigations, sampled 1.5 s after load without scrolling. Resource Timing transferSize excludes HTML. First paint of content can precede API results.

Route | First contentful paint (ms) | First / repeat kB | Longest main thread task (ms, >=50)
---|---:|---:|---:
/ | 132 | 72 / 20 | none
/production/art | 68 | 556 / 1285 | none
/production/matches | 32 | 68 / 6 | none
/game/mechanics | 28 | 105 / 6 | 145 first, 140 repeat
/world/provinces | 40 | 2933 / 2875 | none
/game/effects | 28 | 6213 / 26 | none

Node RSS rose from 30 to 248 MiB across the run. No sustained load or leak test. Five warm validation requests took 135–161 ms. A concurrent GET / started 25 ms later took under 1 ms each time.

Prioritize validators for world assets (map.jpg has no ETag, Last-Modified or Cache-Control), smaller effects previews, and profiling mechanics rendering (3286 elements). Art fetched different thumbnails on revisit even with a 7 s observation window. Check viewport and layout before attributing that to cache misses. No runtime changes.
