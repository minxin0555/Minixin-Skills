# Last resort: official IGV MCP (`igvteam/igv-mcp`)

Use only when the batch methods cannot run in the current environment, or the user explicitly wants an interactive, live IGV session driven by the agent.

## 1. Setup

- The MCP server talks to a running IGV through IGV's batch port. The batch-mode default `PORT_ENABLED=false` therefore does **not** apply here.
- Prefer a **separate IGV instance** rather than the user's open IGV: launch it with the isolated recipe from `isolated-launch.md`, but without `-b`, with `PORT_ENABLED=true` in its `prefs.properties`, and a non-default port (`PORT_NUMBER=60161` in the same `prefs.properties`, or `-p 60161` on the command line). Point the MCP server at that port if its configuration allows it.
- Only connect to the default port `60151` if no one else's IGV is using it, or the user explicitly asks you to drive their own IGV.
- Check the live MCP tool list for exact tool names and parameters; they may change between releases.
- `snapshot` writes the image on the host where IGV runs; it does not return image bytes. Make sure `snapshotDirectory` is a path the caller can access.
- The standard toolset may not expose `preference`; put view settings (`SAM.MAX_VISIBLE_RANGE`, soft-clips, downsampling, fonts) in the instance's `prefs.properties` before starting it, and load the Session XML template from `view-recipe.md` (via the load tool) to get the same layout as batch mode.

## 2. Tool map

| Category | Tools | Usage |
| --- | --- | --- |
| Session | `new`, `saveSession` | `new` before a fresh task; `saveSession` for `review_session.xml`. |
| Genome & data | `genome`, `load` | Reference + tracks, or load the session template. |
| Navigation | `goto`, `zoomin`, `zoomout` | 1-based `contig:start-end`; adjust zoom if needed. |
| Region | `region` | Highlight the locus. |
| Track display | `collapse`, `squish`, `expand`, `setColor` | `expand` for the default look. |
| Alignment layout | `group`, `sort`, `viewAsPairs` | As in batch mode. |
| Signal overlay | `overlay`, `separate` | Combine/split wig-type tracks. |
| Snapshots | `snapshotDirectory`, `maxPanelHeight`, `snapshot` | `maxPanelHeight 860`, explicit `.png` names. |

## 3. Sequence

1. `new` → load the session template (or `genome` + `load`) → `snapshotDirectory` → `maxPanelHeight 860`.
2. Per locus: `region` → `goto` overview → `snapshot` → `goto` detail → `snapshot` (same windows and filenames as batch mode).
3. `saveSession /abs/out/review_session.xml`.

Pitfalls:
- The IGV instance is long-lived: call `new` when switching projects or genomes so old tracks do not leak into new screenshots.
- Windows wider than `SAM.MAX_VISIBLE_RANGE` show coverage only; if the preference cannot be changed, use a tighter `goto`.
- Do not spend many calls nudging zoom/pan; if a view needs extensive manual exploration, leave it to the user via `review_session.xml`.
