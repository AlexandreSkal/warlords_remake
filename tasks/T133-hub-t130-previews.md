---
id: T133
title: Show the T130 Dwarf Infantry tiers in the Hub art pipeline
status: done
implementer: claude
reviewer: claude
branch: claude/T133-hub-t130-previews
depends_on: [T130, T131]
area: [hub, art]
scope: [hub/**, content/art/**, art/pipeline/tools/**, tasks/T133-hub-t130-previews.md, PROGRESS.md]
validation: [e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-22): import the T130 previews into the Hub. T131
added a rough `model/assembled` preview without knowing T130 had built the
real assembly (gear on sockets, swapped by upgrade tier). The Hub should
show the T130 result: tier 1 and tier 2 assembled, the Attack per tier,
the tier-2 gear concepts and models, and the rig file.

## Requirements

1. Export a static GLB per tier from `art/models/dwarves/dwarf-infantry/dwarf-infantry.blend`
   (Idle first frame) so the Hub can show them in 3D.
2. Import with `art-cli.js`:
   - `model/assembled` v002 (tier 1, based on v001), `model/assembled-t2` v001;
   - `concept/helmet-t2`, `concept/axe-t2` (approved in T130);
   - `model/helmet-t2`, `model/axe-t2` (Tripo HD v3.1);
   - `animation/attack` (tier 1) and `animation/attack-t2` (Tripo slash, T130);
   - `rig/body` v002: the T130 blend with sockets, tiers and actions, plus `gear-tiers.json`.
3. The Full unit section shows every approved `model/assembled*` slot
   (tier 1 and tier 2) next to the WBC2 portrait.

## Acceptance checks

- [x] e2e: the Full unit section lists every approved assembled slot.
- [x] Manual: the dwarf page shows both tiers, the 3D views open, the
      attack videos play.

## Implementer report

Claude, 2026-12-22, manual session.

- `art/pipeline/tools/export_tier_glb.py`: opens the T130 blend, applies the
  tier with its `apply_tier.py`, poses Idle frame 1 and exports the visible
  meshes. First export left the gear at its rest place (the exporter drops
  socket parents); the script now bakes each piece's posed world matrix.
  Checked with `render_views.py`: gear on head, hand and forearm in both tiers.
  Outputs `~/Projects/warlords-media/dwarves/dwarf-infantry/tiers/tier{1,2}.glb`
  (25k triangles, about 3.2 MB each).
- Imported with `art-cli.js`: `model/assembled` v002 (tier 1, approved,
  replaces the T131 preview), `model/assembled-t2` v001 (approved),
  `concept/{helmet,axe}-t2` and `model/{helmet,axe}-t2` (approved),
  `animation/attack` and `attack-t2` (Tripo slash, soft_fail, in review until
  T132), `rig/body` v002 (T130 blend + `gear-tiers.json`, approved).
- Hub: the Full unit section shows every approved `model/assembled*` slot.
- Checks: `npm test` 183/183, `npx playwright test` 150/150 (the e2e for
  the tier-2 slot failed before the change); real page on a private port
  shows both tiers in image and 3D, the attack videos play, no console errors.

No independent reviewer ran.

## Review

Owner approved the merge on 2026-12-22. No independent reviewer ran.
