---
id: T126
title: Install Unreal Engine 5.9 and test it as the Warlords engine
status: in-progress
implementer: claude
reviewer: claude
branch: claude/T126-unreal-spike
depends_on: []
area: [infra]
scope: [unreal/**, tasks/T126-unreal-spike.md, .mcp.json, PROGRESS.md]
validation: [unit, manual]
critics: [critic-architecture]
max_attempts: 2
attempts: 0
needs_owner_approval: true
waiting_on: owner
owner_action: Download the Unreal Engine 5.9 Linux zip from https://www.unrealengine.com/linux (Epic login) and give its path.
---

## Goal

Decide with measurements, not opinions, whether Warlords moves from Godot 4
to Unreal Engine 5.9 (owner, 2026-12-22: "the best of everything, whatever
the difficulty", with elaborate animation as the main reason). This is a
spike: nothing in `game/`, `bridge/` or `simulation/` changes.

## Context

- pc-gamer: Ryzen 9 5900XT (16 cores / 32 threads), 32 GB RAM + 31 GB zram,
  RX 9060 XT 16 GB on RADV (Vulkan 1.4), 1.3 TB free on /home.
- UE 5.9 was released on 2026-12-10. The precompiled Linux build is behind
  an Epic login, so the owner downloads it; agents never handle the login.
- Unreal MCP (Epic) is an editor plugin, experimental since 5.8, serving
  MCP at http://127.0.0.1:8000/mcp for local clients only.
- `blender-mcp` is already installed on pc-gamer.
- Risk to watch: C++ compiles with 32 parallel jobs can exceed 32 GB RAM;
  UnrealBuildTool is limited to 16 parallel actions.
- Blueprints are binary. Agent rule for this spike: logic in C++, data in
  text files, Blueprints only as thin glue.

## Scope

`unreal/` (install scripts, notes, spike project), `.mcp.json`, this file,
`PROGRESS.md`. The engine itself installs to `~/UnrealEngine/`, outside the
repository.

## Requirements

1. Scripted install from the owner's zip into `~/UnrealEngine/UE_5.9`,
   with the UnrealBuildTool parallel limit and a desktop launcher.
2. Editor starts on pc-gamer (Vulkan, RX 9060 XT).
3. Spike project `unreal/WarlordsSpike` (C++) with Unreal MCP enabled and
   Claude Code connected to it; the agent performs real editor actions.
4. Import a Blender model sent by the owner, play an animation in the
   editor.
5. Measure: first shader compile time, C++ compile time and peak RAM,
   editor RAM, FPS with 400 animated units.
6. Compile the current `simulation/` core as a UE module (read-only use).

## Acceptance checks

- [ ] `unreal/scripts/test_install_engine.sh` passes (install script on a
      fake engine zip).
- [ ] Editor opens the spike project; Claude Code lists Unreal MCP tools.
- [ ] Owner's Blender model imported and animated in the editor.
- [ ] Measurements recorded in `unreal/NOTES.md` with a go/no-go summary.

## Implementer report

(Changed files, test output, measurements, blockers.)

## Review

(No independent reviewer runs in a manual Claude session.)
