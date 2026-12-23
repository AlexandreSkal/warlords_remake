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
owner_action: Install the SSH key ~/.ssh/n150-homelab.pub (made on pc-gamer) on the N150, for a user that may run Docker.
---

## Goal

Owner request (2026-12-22): include the Warlords Hub in the homelab.

## Context

- The homelab is the owner's N150 mini PC (`n150-alex.local`, Debian 13).
  Seen from the LAN on 2026-12-22: Nginx Proxy Manager (80, 443, admin on
  81), Portainer (9000), Home Assistant (8123), Prometheus (9090), SSH (22).
  No SSH access from this PC yet. Not recorded in `knowledge-base`.
- The Hub runs here as the systemd user service `warlords-hub`, port 5173.
  Lingering is off, so it runs only while the owner is logged in.
- It writes `content/`, reads `reverse-engineering/extracted/` (about 1.5 GB)
  and `~/Projects/warlords-media/` (about 0.5 GB), both outside git, and its
  Update button runs Codex in this checkout.
- It has no sign-in, and anyone who reaches it can edit, delete art and
  start Update. Unlisted host names get HTTP 421 (`HUB_ALLOWED_HOSTS`).

## Options

- A (recommended). The Hub stays on this PC; Nginx Proxy Manager on the N150
  gets a proxy host for it (this PC, port 5173). The name must resolve on the
  LAN and be listed in `HUB_ALLOWED_HOSTS`. One copy of the content, and Update and the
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

Prepared on pc-gamer (2026-12-22); the N150 side is not done:

- Owner: "do it whichever way you can". Taking option A: the Hub stays on
  pc-gamer and the N150 forwards a port to it, so no DNS name is needed.
  Planned address: `http://n150-alex.local:5173`, LAN only.
- Lingering is on, so the Hub starts at boot without a login (not yet tested
  with a restart of the PC).
- The Hub accepts the hosts `n150-alex.local` and `192.168.68.76` through the
  user drop-in `warlords-hub.service.d/homelab.conf` (not in the repository).
- Blocked: the N150 refuses SSH from pc-gamer and no access is recorded here.

## Review
