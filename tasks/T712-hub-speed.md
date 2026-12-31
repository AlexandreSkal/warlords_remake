---
id: T712
title: Speed up the Hub and paginate owner tasks
status: done            # todo | in-progress | review | changes | blocked | done | retired
implementer: codex       # claude only in a session the owner opened
reviewer: codex
branch: codex/T712-hub-speed
depends_on: []
area: [hub]             # hub | simulation | gameplay | data | art | infra | docs
scope: [hub/**]  # globs this task may edit; used for the overlap check
validation: [unit, e2e, manual]      # unit | e2e | manual
critics: [critic-architecture]
max_attempts: 2
attempts: 1
needs_owner_approval: false
waiting_on:             # owner, when the owner must act
owner_action:           # what the owner must do, one line
---

## Goal

Show five newest owner tasks with pagination and full Tasks link. Optimize maps, effects, art and mechanics. Repeat T711 measurements.

## Implementation and measurements

- Home shows five of 148 owner tasks, highest task number first, with Previous, Next and All tasks. Feedback keeps its own destination.
- Map files use the existing sendBody validators and compression. Effects use 480 px WebP posters. Art requests 160 px covers on demand and keeps higher density and original fallbacks.
- Mechanics measures candidate dimensions first and positions cards only once. Seven paired Node runs using live segments at 1200 by 720 produced identical results, median 392.27 to 13.49 ms under concurrent test load. This measures layout computation alone.
- Repeated T711 with the same Chromium script twice on port 5174 against the primary content. Resource transfer in decimal kB, first/repeat: Home 72/20 (797 to 519 elements), Art 174/266, Matches 68/6, Mechanics 105/6, Provinces 2696/15, Effects 937/26. Art still requests different lazy covers on revisit. No guarantee of faster first paint.
- Red checks saw six owner tasks, missing ETag, slow layout, oversized cover and original poster. Green checks passed all 419 unit and 43 targeted browser tests. Content validation had no errors.

## Review

Independent Codex architecture review found no blockers. Revalidation still reads the file to hash it. The synthetic layout timing can vary under load.

VERDICT: approve

Full suite: 245 browser tests passed. Earlier runs exposed shared fake launch logs in phone Flow and building level tests. Both now count from the start of the test. Follow-up review approved.
