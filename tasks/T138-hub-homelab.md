---
id: T138
title: Make the Warlords Hub available from the owner's homelab
status: blocked
implementer: claude
reviewer: claude
branch: claude/T138-hub-homelab
depends_on: []
area: [infra, hub]
scope: [hub/systemd/**, hub/README.md, tasks/T138-hub-homelab.md, PROGRESS.md, AGENTS.md]
validation: [manual]
critics: [critic-security]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Say what the homelab is (machine, how to reach it, dashboard or proxy used) and choose link/proxy (A) or move the Hub there (B).
---

## Goal

Owner request (2026-12-22): include the Warlords Hub in the homelab.

## Context

- No homelab is recorded in this repository, in `home-repo` or in
  `knowledge-base`; they only describe this PC and its two Windows VMs.
- The Hub runs here as the systemd user service `warlords-hub`, port 5173.
  Lingering is off, so it runs only while the owner is logged in.
- It writes `content/`, reads `reverse-engineering/extracted/` (about 1.5 GB)
  and `~/Projects/warlords-media/` (about 0.5 GB), both outside git, and its
  Update button runs Codex in this checkout.
- It has no sign-in, and anyone who reaches it can edit, delete art and
  start Update. Unlisted host names get HTTP 421 (`HUB_ALLOWED_HOSTS`).

## Options

- A (recommended). The Hub stays on this PC; the homelab gets a dashboard
  entry or a reverse proxy name. One copy of the content, and Update and the
  agents keep working. The PC must be on; enable lingering so the Hub starts
  at boot.
- B. The Hub runs on the homelab. Available with the PC off, but it needs
  the 2 GB of files outside git, a second checkout whose edits must be synced
  with this one, and Codex there for Update.

## Requirements

1. Reachable on the LAN by the chosen name, starting at boot.
2. Not exposed to the internet without authentication in front of it.
3. No secrets in the repository; setup documented in `hub/README.md`.

## Acceptance checks

- [ ] The Hub opens by the homelab name from another machine: a page, a 3D
      view, a video with seeking and an upload.
- [ ] It still answers after a restart of the host.

## Implementer report

## Review
