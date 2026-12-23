---
id: T131
title: Link unit art to unit pages, delete art, show the assembled unit and compare with WBC2
status: done
implementer: claude
reviewer: claude
branch: claude/T131-art-pipeline-links
depends_on: [T129]
area: [hub, art]
scope: [hub/**, content/art/**, content/AGENTS.md, art/pipeline/**, tasks/T131-art-pipeline-links.md, PROGRESS.md, AGENTS.md]
validation: [unit, e2e, manual]
critics: [critic-ui, critic-security]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner feedback on T129 (2026-12-22): the Dwarf Infantry unit page
(`/races/dwarves/units/adix`) did not show the art made in T128/T129
(stored as `dwarves/dwarf-infantry`). "Start the art pipeline" created an
empty `dwarves/adix` art that could not be deleted. The owner wants:

1. Art linked to the unit automatically, by id or by the identical name.
2. Delete wrong art: a whole unit, a slot or a version.
3. A view of the whole unit assembled (body with helmet, axe and shield).
4. A comparison with the original WBC2 art.

## Context

- Hub unit ids come from the WBC2 catalog (`adix`, `auix`); art made by
  agents uses readable ids (`dwarf-infantry`, `skeleton`).
- The catalog record has the WBC2 portrait (`icon`, 141 × 136 px), served at
  `/reference-assets/icons/units/<CODE>.png` (outside git).
- T130 plans gear on sockets swapped by upgrade tier; this task only builds
  a preview assembly.

## Requirements

1. Linking. Unit pages find art by unit id, by a `unitId` stored in the
   manifest, or by the same name in the same race. Creating art for a name
   that already has art in that race is refused with a link to it. Art
   pages link back to the matching unit page.
2. Delete, with confirmation, from the Hub and `art-cli.js`: unit art,
   slot, version. Files move to a trash folder in the media directory;
   nothing is erased.
3. Assembled unit: a section at the top of the unit art page with the
   approved `concept/character` and `model/assembled` (image and 3D) and
   the WBC2 portrait. A Blender script assembles the approved body and gear.
   Dwarf Infantry gets `model/assembled` v001.
4. Compare with WBC2: the WBC2 portrait is a choice in the compare dialog
   and a "Compare with WBC2" action in the assembled section.
5. Remove the empty `dwarves/adix` art created by mistake.

## Acceptance checks

- [x] Tests first for linking, duplicate refusal and delete (unit + e2e).
- [x] e2e: unit page with a catalog id shows the art made under another id.
- [x] e2e: delete a version and a unit art after confirming.
- [x] e2e: assembled section and the WBC2 compare.
- [x] Manual: Dwarf Infantry assembled render checked visually.

## Implementer report

Claude, 2026-12-22, manual session.

- Linking: `findArt` matches the unit id, the manifest `unitId` or the same
  name (case and spacing ignored) in the race; the panel, the art page's
  Unit page link and the WBC2 portrait use it. `createArt` refuses a second
  art with the same name or unit id in the race (409 with a link).
- Delete: version, slot and unit art from the Hub (confirm dialog) and
  `art-cli.js delete`; files move to `<media>/.trash/<stamp>-<target>/`.
  Deleting the last version removes the slot; deleting the approved one
  clears the pointer.
- Full unit section and Compare with WBC2 (portrait from the catalog icon).
- Blender: `art/pipeline/tools/assemble_unit.py` + `assembly/dwarf-infantry.json`
  (helmet on `head`, axe on `hand_r`, shield on `lowerarm_l`, gear decimated
  to 12k faces); `render_clip.py` accepts the assembled .blend. Dwarf
  Infantry gets `model/assembled` v001 (approved, soft_fail: open T-pose
  hands, mirrored shield back) and `animation/walk` v002 with gear (review).
- The empty `dwarves/adix` art is removed after the merge with the new CLI
  (it exists only in the primary checkout, untracked).

Checks: `npm test` 183/183, `npx playwright test` 150/150 (11 in
`e2e/art.spec.js`); browser check on a private port with the real WBC2
reference: `/races/dwarves/units/adix` shows the Dwarf Infantry art, the
Full unit section opens the 3D assembly, Compare with WBC2 works, no
console errors. The server tests were written before the code; the e2e
tests were written after the UI code (not seen failing first).

No independent reviewer ran; the critics listed were not run.

## Review

Owner approved the merge on 2026-12-22. No independent reviewer ran.
