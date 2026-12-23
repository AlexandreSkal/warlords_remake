---
id: T129
title: Hub art pipeline per unit with concept, gear, 3D and animation versions
status: done
implementer: claude
reviewer: claude
branch: claude/T129-hub-art-versions
depends_on: [T128]
area: [hub]
scope: [hub/**, content/art/**, content/AGENTS.md, tasks/T129-hub-art-versions.md, PROGRESS.md, AGENTS.md]
validation: [unit, e2e]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 1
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

Proposed design (from T128 research; owner confirms open points):

1. **Data model, files only.** Per unit
   `content/races/<race>/units/<unit>/art/art.json` plus
   `art/<stage>/<slot>/vNNN/version.json` and the files of that version.
   - Stages and slots as in `art/pipeline/README.md`: concept (`body`,
     one slot per gear piece), views, model, rig, animation (`walk`,
     `attack`, `death`, `idle`, ...).
   - `art.json` keeps, per slot: `approved` (version id or null),
     `status` (`wip | review | approved | retake`), `requests[]` (note,
     from version, date).
   - `version.json`: id, created, author (owner, claude, codex, tripo),
     reason, based_on, files, tool data (Tripo task id, model version,
     settings, credits), status.
   - Versions are immutable; approving moves the pointer; a new version
     never overwrites an old one; "go back to vN" approves vN again.
2. **Large files.** Images and MP4 previews under ~5 MB in git; GLB, FBX
   and blend files in `~/Projects/warlords-media/` (outside git) or Git
   LFS, referenced by path and sha256. Owner decides LFS or outside git.
3. **Unit page "Art" panel** (replaces or sits next to the Model panel):
   one row per stage, one card per slot showing the approved version
   (image, video player or 3D viewer), its status, version count, and
   buttons: History, Compare, Upload new version, Request new version,
   Approve (on a non-approved version).
4. **History**: timeline of versions per slot, newest first, thumbnails,
   badges Approved / Latest / Retake, notes.
5. **Compare**: two versions side by side; for images an A/B wipe slider;
   for videos synchronised playback with frame step (1/fps); for models
   two viewers with a shared camera.
6. **Upload**: drag and drop into a slot creates vNNN+1 with a note; the
   server validates type and size, writes atomically, never overwrites.
7. **Request new version**: note plus base version; writes the request to
   `art.json` and a feedback item, so the next agent run (or the owner)
   produces it. Agents add versions through the same API or files.
8. **Overview page** `/production/art`: every unit with its stage progress
   (concept → views → model → rig → animation) and pending requests.
9. Pilot data: import the Dwarf Infantry v001 files from T128 and the
   Skeleton files from T121-T125 as the first versions.

## Acceptance checks

- [x] Tests first for the manifest validation and the routes.
- [x] e2e: view approved version, open history, compare two versions,
      upload a new version, approve it, request a new one.

## Implementer report

Claude, 2026-12-22, manual session. Branch `claude/T129-hub-art-versions`.

Changes from the proposed design:
- Manifests live in `content/art/<race>/<unit>/art.json`, not under
  `content/races/`, because dwarves and undead units are not in content
  yet. One manifest per unit holds every slot and version (no separate
  `version.json`); versions are append only and approving moves a pointer.
- Owner decision (2026-12-22): heavy files outside git. Images stay in
  `content/art/`; video, GLB, FBX and blend go to `~/Projects/warlords-media/art/`
  (`HUB_ART_MEDIA_DIR`), referenced by name, size and sha256.
- Verdicts from mr-mak-workspace: each version can carry
  `pass | soft_fail | hard_fail` with a reason; hard_fail cannot be approved.
- Requests are stored in `art.json` and counted on the overview; they do
  not create a feedback item yet (requirement 7 partly done).
- Model compare shows two viewers on demand, without a shared camera.
- Upload is a file field, not drag and drop.

Added: `hub/server/art.js` (API, storage, Range media route, symlink
refusal, serialized writes, exclusive file creation), `hub/server/art-cli.js`,
pages `/production/art` and `/production/art/<race>/<unit>`, the Art pipeline
panel on unit pages, meshopt decoding in the viewer (CSP gains
`wasm-unsafe-eval` for its WebAssembly).

Pilot data imported with the CLI: Dwarf Infantry (4 concept slots, views,
3 model versions of the body, gear models, rig, walk; shield model is
soft_fail with an open request for a back view) and Skeleton (concept,
views, Blender model, walk/attack/death).

Checks: `npm test` 179/179, `npx playwright test` 146/146 (7 in
`e2e/art.spec.js`), `art-cli.js validate` 2 units no problems, real data
checked in a browser on a private port (pages, video, 3D view of the Tripo
axe GLB, no console errors).

No independent reviewer ran; the critics listed were not run.

## Review

Owner approved the merge on 2026-12-22. No independent reviewer ran.
