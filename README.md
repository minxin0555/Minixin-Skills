# Minixin-Skills

This repository collects public Codex skills maintained for repeatable local AI workflows. Each skill is a self-contained directory with a `SKILL.md` entry point and any supporting references or scripts it needs.

## Public Skills

### `igv-snapshot`

Automated IGV (Integrative Genomics Viewer) screenshot workflow for AI agents.

Use it when an agent needs to render genomic loci from BAM, CRAM, VCF, BED, or BigWig tracks into legible PNG snapshots and generate a `review_session.xml` for later manual inspection in desktop IGV.

The skill emphasizes:

- isolated, port-free headless execution (port-free `Xvnc`, bundled JDK, temporary `igvDirectory`, `PORT_ENABLED=false`)
- high-readability defaults via pre-seeded `prefs.properties` and a Session XML template (enlarged fonts, fixed coverage height, `EXPANDED` / `THIRD_GEN` long-read styling, `maxPanelHeight 860`)
- two-scale windowing (overview `±10 kb` and bounded detail view) with adaptive downsampling for extreme-depth loci
- a clear fallback ladder from isolated batch runs to simpler wrappers (`xvfb-run` / `igv.sh`) and finally the official IGV MCP (`igvteam/igv-mcp`)

## Directory Layout

```text
.
├── science/
├── tools/
│   └── igv-snapshot/
└── _backup/
    ├── science/
    └── tools/
        └── igv-snapshot/
```

## Skill Format

Each skill uses `SKILL.md` as its entry point. The frontmatter declares the skill name, trigger description, and version:

```yaml
---
name: example-skill
description: Short trigger and usage description.
version: "1.0"
---
```

Supporting materials such as references, scripts, and assets should stay inside the relevant skill directory.

## Versioning

Versions are tracked in `SKILL.md`.

- Minor updates increment the decimal version, for example `1.0` to `1.1`.
- Major rewrites move to the next major version, for example `1.7` to `2.0`.
- If a skill also has `meta.json`, its version should match `SKILL.md`.

## Backups

Version snapshots are stored under `_backup/<category>/<skill-name>/<skill-name>_v<version>/`.

Each backup snapshot should represent the completed version of that skill and include a `CHANGELOG.md` when update details are known.
