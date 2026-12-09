# Warlords Hub

Use Node.js 26 on the Linux host. From the repository root:

```sh
cd hub
npm install
npm start
```

Open http://localhost:5173 on the host or http://HOST_LAN_IP:5173 from another machine on the same network. The default bind address is `0.0.0.0:5173`. This app accepts feedback without signing in, so run it on a trusted network. Set `HUB_HOST=127.0.0.1` for host-only access.

```sh
HUB_HOST=0.0.0.0 HUB_PORT=8080 HUB_REFERENCE_DIR=/path/to/extracted npm start
npm test
```

Dependency installation requires registry access or a populated npm cache. Once installed, the app and model viewer work offline.

## Service

On the host the Hub runs as a systemd user service. The unit file is
`systemd/warlords-hub.service`, symlinked into `~/.config/systemd/user/`:

```sh
ln -sf "$PWD/systemd/warlords-hub.service" ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now warlords-hub
systemctl --user restart warlords-hub      # after server changes
journalctl --user -u warlords-hub -f       # logs
```

It starts with the owner's login session; `sudo loginctl enable-linger asantos`
makes it start at boot.

## Design content

Add UTF-8 JSON files under `../content/`. Use lowercase letters, digits, and hyphens for the filename without the extension. The filename is the record ID. Edits appear on the next page load.

| Location | Fields |
| --- | --- |
| `races/<race>.json` | `name`, `description`, `worlds` (array of world IDs), `draft` (boolean) |
| `units/<race>/<unit>.json` | `name`, `description`, `role`, `stats` (object), `damageCalculation` (text), `model` (relative asset path or null), `draft` |
| `worlds/<world>.json` | `name`, `description`, `maps` (array of names or placeholder objects), `draft` |

For models, export standard glTF 2.0 from Blender without optional geometry or texture compression, copy the `.glb` or `.gltf` and accompanying assets to `content/models/`, and set `model` to a path like `humans/peasant.glb`. Keep external buffers and PNG, JPEG or WebP textures in that directory tree and use relative URIs. The viewer uses local Three.js modules and requires WebGL 2.

## Reference data

The default reference directory is `../reverse-engineering/extracted/` relative to the Hub. Override it with `HUB_REFERENCE_DIR` (relative overrides resolve from the working directory). The Hub reads `units.json`, `units-merged.json`, `buildings.json`, and `spells.json` at runtime. It expands grouped manual units into rows carrying their race and uses the available keys as table columns. Open a record to inspect its fields. The `raw` field is collapsed in details and omitted from tables and comparisons.

## Feedback and Update

Comments are JSON files named `content/feedback/<id>.json`. Each holds one comment:

```json
{
  "id": "eaca627e-5f71-4508-ba0e-f9b4d7d0ea14",
  "target": { "path": "units/humans/peasant.json", "field": "stats.hits" },
  "text": "Consider a lower starting value.",
  "suggestion": "",
  "status": "pending",
  "createdAt": "2026-12-08T12:00:00.000Z",
  "updatedAt": "2026-12-08T12:00:00.000Z"
}
```

Design item paths are relative to `content/`. A null field targets the whole page or item. The `units` field on a race targets its roster, which is assembled from the unit files. Collection targets use logical paths such as `content/races/`. Reference targets use the logical path `reverse-engineering/extracted/<file>.json`, regardless of configuration, with `#<zero-based row index>` for an individual record. Manual unit indices use the flattened table order. Row indices identify the current file order and can shift when an extraction is regenerated. Reference feedback is stored alongside design feedback.

Update saves a snapshot of the pending comment IDs and an ISO 8601 timestamp in
`content/feedback/update-request.json`, then starts one `claude -p` process in
the repository root. Set `CLAUDE_BIN` in the Hub service environment to
override the default executable, `claude`. The HTTP response reports when
the run starts and includes its log filename. An Update during a run returns
HTTP 409. With no pending comments, Update reports that there is nothing to
process.

The process receives the comments as labeled, untrusted JSON via standard
input. Its tools are Read, Glob, Grep, and Edit and Write scoped to
`content/`. Bash, web tools, and MCP tools are disabled. Claude is instructed
to edit only the targeted design JSON and set each handled comment to
`done` with a new `updatedAt`. Reference and collection comments stay pending
for manual review.

Each run writes stdout and stderr to a gitignored
`hub/logs/update-<timestamp>-<run-id>.log` file. Changes are left uncommitted
for the owner to review.
