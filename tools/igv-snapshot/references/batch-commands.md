# Batch script: template and command reference

## 1. Template (session-based, two scales per locus)

```text
# --- Load tracks and layout from the session template ---
new
load /abs/out/snapshot_session.xml

# --- Normal-depth alignment preferences (temporary, reset when IGV exits) ---
preference SAM.DOWNSAMPLE_READS false
preference SAM.MAX_VISIBLE_RANGE 150
preference SAM.SHOW_SOFT_CLIPPED true

# --- Output ---
snapshotDirectory /abs/out/png
maxPanelHeight 860
# Optional if tracks render late on slow/network storage:
# setSleepInterval 500

# --- Locus L01: point breakpoint chr1:1000500 ---
region chr1 1000500 1000501
goto chr1:990500-1010501
snapshot L01_overview_chr1_990500_1010501.png
goto chr1:999500-1001500
snapshot L01_detail_chr1_999500_1001500.png

# --- Locus L02: extreme locus (300 kb interval) -> switch on downsampling ---
preference SAM.DOWNSAMPLE_READS true
preference SAM.MAX_LEVELS 40
preference SAM.MAX_VISIBLE_RANGE 600
region chr2 5000000 5300000
goto chr2:4990000-5310000
snapshot L02_overview_chr2_4990000_5310000.png
goto chr2:4998000-5302000
snapshot L02_detail_chr2_4998000_5302000.png
# back to normal for the following loci
preference SAM.DOWNSAMPLE_READS false
preference SAM.MAX_VISIBLE_RANGE 150

# --- Review session with all regions, for manual follow-up in desktop IGV ---
saveSession /abs/out/review_session.xml

exit
```

Notes:
- `region` highlights are added before the `goto` so they appear in both snapshots, and they accumulate — the final `saveSession` therefore contains every locus as a region; in desktop IGV, open it and use **Regions → Region Navigator** to jump between loci. Recent IGV releases accept an optional description as a 4th argument (`region chr1 1000500 1000501 L01`), which shows up in the navigator; drop it if the installed version rejects it.
- `review_session.xml` stores absolute track paths of the machine that ran IGV. If the user opens it elsewhere, the paths must be valid there (edit them or mirror the directory layout).
- Without a session template (fallback), replace the first block with `genome /abs/ref.fa` + `load /abs/sample.bam` and add `expand` after each `goto`; coverage height and `experimentType` then stay at IGV defaults.
- Short-read extras, only if helpful: `viewAsPairs`, `group pairOrientation`, `sort base chr1:1000500` (at a point variant).

## 2. Command reference

| Command | Syntax | Notes |
| --- | --- | --- |
| `new` | `new` | Clears tracks/regions. Start every script with it. |
| `load` | `load <path_or_url>` | Loads a track, or a session `.xml` (replaces the current session). Repeat per track. |
| `genome` | `genome <id_or_fasta>` | IGV genome ID (`hg38`) or indexed FASTA. Not needed when a session sets the genome. |
| `preference` | `preference <key> <value>` | Overrides a preference until exit. Does not reliably apply window bounds or port settings — put those in `prefs.properties`. |
| `snapshotDirectory` | `snapshotDirectory <abs_dir>` | Output folder for following `snapshot` calls (create it beforehand). |
| `maxPanelHeight` | `maxPanelHeight <px>` | Max height per panel in snapshots (IGV default 1000; this skill uses 860; `-1` = visible viewport only). |
| `goto` | `goto <contig:start-end>` | 1-based inclusive. Several space-separated loci give a split view. |
| `region` | `region <contig> <start> <end>` | Region-of-interest highlight (1-based inclusive); ≥ 2 bp for a visible marker. |
| `expand` / `squish` / `collapse` | `expand [trackName]` | Track density; no name = all tracks. |
| `sort` | `sort <option> [locus]` | `position`, `base`, `strand`, `quality`, `insertSize`, `sample`, `readGroup`. |
| `group` | `group <option> [tag]` | `strand`, `pairOrientation`, `sample`, `readGroup`, `library`, `tag <TAG>` (e.g. `HP`). |
| `viewAsPairs` | `viewAsPairs [true\|false]` | Paired-end display (short reads). |
| `setSleepInterval` | `setSleepInterval <ms>` | Delay between commands for slow I/O. |
| `saveSession` | `saveSession <abs.xml>` | Writes current genome/tracks/layout/regions to a session file. |
| `snapshot` | `snapshot <name.png>` | Saves into `snapshotDirectory`; always give an explicit `.png` name. |
| `exit` | `exit` | Mandatory last line; otherwise IGV stays open forever. |

## 3. Batch pitfalls

- Missing `exit` → the process never ends.
- Window wider than `SAM.MAX_VISIBLE_RANGE` (kb) → reads hidden, only coverage shown.
- Spaces in paths → command parsing breaks (whitespace-delimited).
- Half-rendered tracks on slow network filesystems → add `setSleepInterval 500`–`1000`.
- Very deep / huge windows with downsampling off → IGV layout can hang; use the downsampling switch.
