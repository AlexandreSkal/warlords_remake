---
id: T148
title: Genealogy canvas for unit art
status: review
implementer: claude
reviewer: claude
branch: claude/T148-art-genealogy
depends_on: [T147]
area: [hub, art, docs]
scope: [hub/public/**, hub/server/art.js, hub/server/art-cli.js, hub/test/**, hub/e2e/**, hub/README.md, content/AGENTS.md, content/art/**/art.json, art/pipeline/README.md, tasks/T148-art-genealogy.md, PROGRESS.md]
validation: [unit, e2e, manual]
critics: [critic-ui]
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on:
owner_action:
---

## Goal

Owner request (2026-12-23): a canvas, like the node graph of Tripo Studio, that
shows how the art of a unit was made: from the concept options, to the chosen
and refined concept, to each part, its views and 3D, the assembled unit, the
rig and the animations. It replaces the History list.

This is step 1 of 3, view and review. Not here: branching from a card with a
request (step 2) and combining parts of different branches (step 3).

## Requirements

1. Each version can record what it was made from in other slots (`sources`,
   for example `concept/axe@v001`), beside `basedOn` in its own slot. Agents
   set it with `art-cli.js`; it must exist and never form a loop. Deleting a
   version hands its origins to what was made from it.
2. `/production/art/<race>/<unit>/tree` draws the versions as cards joined by
   lines, left to right. Drag to move, wheel or buttons to zoom, Fit to see all.
3. A slot shows its latest version; its older ones open on demand, one slot or
   all. Gear tiers branch from the item they upgrade.
4. What the approved versions came from stands out; rejected and replaced
   versions are faded. Choosing a card lights its whole lineage.
5. The chosen card shows its media, origin and results, and can be approved,
   sent back with a request or deleted.
6. A version with no recorded origin says so; nothing is guessed.
7. Usable by keyboard and on a narrow screen.
8. The existing art gets its documented origins.

## Acceptance checks

- [x] New unit and browser tests fail before the change and pass after it.
- [x] Checked on the real Dwarf Infantry, wide and narrow.

## Implementer report

- `sources` in the manifest, `art-cli.js add --from` and `link`, checks for
  missing origins and loops, and hand-over on delete: `hub/server/art.js`.
- Graph and layout in `hub/public/art-tree.js`, page in `pages/art-tree.js`.
  The unit page links to it and no longer has the History list; delete a
  version from the canvas.
- Tests written first for the server, CLI and graph. The browser tests were
  written after the page. Unit 195/195; browser 162/162.
- Origins recorded for Dwarf Infantry and Skeleton from the pilot notes, the
  model READMEs and the notes and tool data of each version. Every version of
  both units has one, except concepts that start a branch. `character v001`
  links to `concept/body` because its record lists it as a reference.
- Checked on the real Dwarf Infantry (35 cards, 51 with all versions) and
  Skeleton at 1800, 1500 and 390 px: no console errors, no sideways scroll.
- Not done: pinch zoom on touch (use the buttons), moving single cards, and
  links between different units.

## Review

No independent reviewer ran. Waiting for the owner to approve the merge.
