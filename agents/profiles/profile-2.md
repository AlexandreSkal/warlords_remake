# Profile 2: Codex does everything

Owner decision, 2026-12-14: Warlords work uses only Codex (GPT), so Claude
usage stays free for other work. Claude is not started for this project,
not even for critics.

## Roles

| Role | Agent | Where it runs |
|---|---|---|
| Coordinator | Codex, started by `agents/runner/codex-coordinator.sh` | Owner's Windows machine (Codex is signed in there) |
| Implementer | The coordinator itself, in one worktree per task | Windows clone `C:\Users\Public\Documents\projects\warlords` |
| Reviewer | A fresh read-only `codex exec` per task | Same machine; gates run on `pc-gamer` over SSH |
| Critics | The same reviewer run, using `.claude/agents/<critic>.md` as checklists | Read-only |

## Rules for this profile

- Every run goes through the usage guard with `--agents codex --limit 60`.
  At the limit the run stops; partial work is committed as WIP.
- Code changes follow the TDD skill (`home-repo-tdd`, installed per user
  from the home repo): a test that fails for the expected reason first.
- The reviewer is never the session that wrote the code.
- Merge only when the gates pass on `pc-gamer` and the review has no
  blocking finding; `needs_owner_approval: true` waits as `review`.
- The coordinator does not start new research or reverse-engineering
  tasks, does not change the profile, and does not touch secrets.
- The full procedure is `agents/runner/coordinator-prompt.md`.
