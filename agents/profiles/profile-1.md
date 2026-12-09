# Profile 1: Codex implements, Claude reviews

The active profile is named in `AGENTS.md` ("Active work profile"). A profile
assigns roles; the task flow in `agents/README.md` is the same for every
profile. To switch, copy this file, swap the roles, and change that one line.

## Roles

| Role | Agent | Where it runs |
|---|---|---|
| Coordinator | Claude Code | Owner's Windows machine, over SSH to `pc-gamer` |
| Implementer | Codex (`codex exec`) | Windows clone `C:\Users\Public\Documents\projects\warlords`, one worktree per task |
| Reviewer | Claude Code | `pc-gamer` (runs tests and regenerates data there) |
| Critic | `game-critic` (`.claude/agents/game-critic.md`) | Read-only subagent started by the reviewer |
| Research / RE | Claude Code | `pc-gamer` (Ghidra, REA, game files live there) |

## Rules for this profile

- Code changes are written by Codex. Claude writes task specs, review
  reports, notes from RE work, and coordination docs (`AGENTS.md`,
  `PROGRESS.md`, `agents/`, `tasks/`), not product code. A review finding is
  fixed by sending the task back to Codex, not by Claude editing the branch.
- Codex follows the `tdd` skill: a test that fails for the expected reason
  first, then the code. The task report shows the failing run and the
  passing run.
- Codex has no game files or extracted data on Windows. Tests use small
  fixtures committed under the test folder. Claude regenerates real data on
  `pc-gamer` during review.
- The reviewer merges only when tests pass on `pc-gamer`, the critic has no
  open blocking finding, and `PROGRESS.md` is updated in the merge commit.
