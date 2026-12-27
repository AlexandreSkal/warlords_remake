# Profile 2: Codex does everything

Owner decision, 2026-12-14: Warlords work uses only Codex (GPT), so Claude
usage stays free for other work. Nothing in this profile starts Claude, not
even for critics or when Codex reaches its limit. Only the owner can, by hand
(`claude-manual.md`).

## Roles

| Role | Agent | Where it runs |
|---|---|---|
| Coordinator | Codex, started by `agents/runner/codex-coordinator.sh` | `pc-gamer`, by the systemd user timer `warlords-codex` |
| Implementer | The coordinator itself, in one worktree per task | `pc-gamer`, worktrees next to the main checkout |
| Reviewer | A fresh read-only `codex exec` per task | Same machine |
| Critics | The same reviewer run, using `.claude/agents/<critic>.md` as checklists | Read-only |

## Rules for this profile

- Runs happen at night: hourly from 18:25, ending every day at 05:00
  (owner, 2026-12-14) so Codex has reset when the owner starts work.
  Every run goes through the usage guard with `--agents codex --limit 100
  --stop-at 05:00`; at the limit or the stop time the run ends and the
  next hourly run continues from the WIP.
- Code changes follow the TDD skill (`home-repo-tdd`, installed per user
  from the home repo): a test that fails for the expected reason first.
- The reviewer is never the session that wrote the code.
- Merge only when the gates pass on `pc-gamer` and the review has no
  blocking finding; `needs_owner_approval: true` waits as `review`.
- The coordinator does not start new research or reverse-engineering
  tasks, does not change the profile, and does not touch secrets.
- Each run deletes its own scratch files when it ends ("Scratch files" in `agents/README.md`).
- The full procedure is `agents/runner/coordinator-prompt.md`.
