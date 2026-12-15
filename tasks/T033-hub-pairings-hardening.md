---
id: T033
title: Pairings cleanup and Host header check
status: todo
implementer: codex
reviewer: claude
branch: codex/T033-hub-pairings-hardening
depends_on: [T040, T041, T042, T043, T044, T045]   # deferred behind the redesign (owner, 2026-12-14)
area: [hub]
scope: [hub/server/comparisons.js, hub/server/index.js, hub/server/host-check.js, hub/public/pages/reference-*.js, hub/README.md, hub/test/**, hub/e2e/**]
validation: [unit, e2e]
critics: [critic-security, critic-ui]
max_attempts: 2
attempts: 0
needs_owner_approval: false
---

## Goal

Follow-ups from the T024 review.

1. **Orphaned pairings report.** A pairing whose content file or reference
   key no longer exists is listed on a Reference page section "Orphaned
   pairings" with a Remove button per row (same POST API). Empty state
   "No orphaned pairings.".
2. **Host header allowlist** (DNS rebinding). Requests whose `Host` is not
   `localhost`, `127.0.0.1`, the machine host name, a LAN IPv4 address of
   the machine, or a name in `HUB_ALLOWED_HOSTS` (comma list) get 421.
   Applies to every route; documented in `hub/README.md`.

## Acceptance

- Unit: host check accepts the allowed forms (with and without port) and
  rejects `evil.example`, an empty Host and a mismatched IP.
- e2e: an orphan fixture pairing shows in the report and Remove clears it.
- Follow the `tdd` skill. No secrets in files.
