---
id: T182
title: Dwarf Infantry walk and death from motion capture
status: review
implementer: claude
reviewer: claude
branch: claude/T182-dwarf-infantry-mocap
depends_on: [T179]
area: [art]
scope: [art/pipeline/mocap/**, art/pipeline/tools/mocap.py, art/models/dwarves/dwarf-infantry/animation/**, content/art/dwarves/dwarf-infantry/**, tasks/T182-dwarf-infantry-mocap.md, AGENTS.md, PROGRESS.md]
validation: [manual]
critics: []
max_attempts: 2
attempts: 1
needs_owner_approval: true
waiting_on: owner
owner_action: Watch animation/walk v002 and animation/death v002 of the Dwarf Infantry in the Hub and approve or comment.
---

## Goal

Owner (2026-12-23): the walk is stiff; look for models that animate the body
and take something more realistic, with shoulder movement. The death looks bad
because axe and shield are stuck to the hands; try a different death that
works with them in hand. If none does, one that drops them, with the gear as
separate parts.

## Requirements

1. Walk from real motion, visible shoulder swing, feet do not slide.
2. A death that looks right with axe and shield in hand.
3. Sources free for commercial use, license noted.

## Implementer report

- Walk: 100STYLE `Heavyset` (legs, body) with 40% of `SwingShoulders` (upper
  body). Shoulders swing 44 degrees, before 12. The shield arm turns with the
  chest; the axe arm swings as captured, moved clear of the coat.
- Death: Quaternius `Death01`. Hit, sinks, falls on his back; axe and shield
  end flat on the ground. The gear did not need to be separated.
- Idle, Attack and IdleShield are unchanged.
- `verify.py` passes, the FBX included. New checks: shoulder swing (fails on
  v001), no jerk where the loop closes (found one of 3 cm, fixed), and sliding
  measured at the point that touches the ground.
- 100STYLE is CC BY 4.0: the game credits must name it.

## Review

Checked by the implementer only; no independent reviewer ran.
