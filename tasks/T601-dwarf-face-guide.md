---
id: T601
title: A face guide for each race, and dwarf faces on the hero portraits
status: review
implementer: claude
reviewer: claude
branch: claude/T601-dwarf-face-guide
depends_on: [T600]
area: [art, hub]
scope: [content/art/dwarves/style.json, content/art/dwarves/hero-portraits/**, art/concepts/dwarves/hero-looks/**, art/pipeline/**, hub/server/race-style.js, hub/server/art-cli.js, hub/public/components/race-style.js, hub/test/race-style.test.js, hub/e2e/**, AGENTS.md, PROGRESS.md, tasks/T601-dwarf-face-guide.md]
validation: [unit, e2e]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Look at the eleven new portraits in the Hub, and at the face guide on /races/dwarves
---

## Goal

Owner, 2026-12-28: the portraits do not look like dwarves (only the redone Young Champion is good). Take real references, films,
animation and above all WBC2, and write down what a dwarf looks like, so that the other races do not go wrong each time.

## Requirements

1. `face` and `sources` in `style.json`: checked, printed by `art-cli.js style <race>`, shown on the race page. A race without them gets a warning.
2. Filled for the Dwarves; "Faces" in `art/pipeline/README.md` says how to do it for the next race, with the WBC2 portraits of each.
3. Eleven portraits again with the guide.

## Implementer report

- The old style only gave the mood of a face, forbade a beard wider than the neck and big heads: every picture went back to a human.
- The first try (guide "as wide as high") gave pressed heads like ogres: the guide now asks for a skull of natural height.
- Sources read: Weta on The Hobbit, prosthetics of The Rings of Power, a Trudvang miniature. Their pictures were not looked at or attached;
  the WBC2 portraits were. Which race a WBC2 portrait belongs to was sorted by eye.
- Humans, Daemons and Minotaurs have a style but no `face` yet: the warning shows.
