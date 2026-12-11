---
name: igv-snapshot
description: Drive IGV (Integrative Genomics Viewer) to capture PNG screenshots of genomic loci from BAM/CRAM/VCF/BED/BigWig tracks. Use whenever an AI agent needs to open IGV and take snapshots, e.g. "screenshot these loci in IGV", "IGV snapshots for these SVs / breakpoints / candidate regions", "show ONT/HiFi reads at chr1:xxx in IGV", "batch IGV screenshots on a headless Linux server". Encodes a proven setup: isolated IGV instance (own JDK, temporary igvDirectory, PORT_ENABLED=false, port-free Xvnc virtual display), pre-seeded prefs.properties with enlarged fonts, a Session XML template that fixes coverage height and long-read style, a two-scale (overview + detail) window rule, adaptive downsampling for extreme-depth loci, and a review_session.xml with all regions for later manual review in IGV. Falls back from the proven method to simpler launches, and only then to the official IGV MCP (igvteam/igv-mcp). Skip for: locus discovery, biological interpretation, or non-IGV genome browsers.
version: "1.0"
---

# igv-snapshot — IGV screenshots for AI agents

Goal: for every requested locus, produce IGV `.png` snapshot(s), plus a `review_session.xml` that reopens all loci as highlighted regions in desktop IGV. This skill covers **only the mechanics of getting IGV to render and save the screenshots**. Anything beyond that (extra tracks, custom styling, follow-up analysis) is decided at execution time based on the user's request.

This file is the entry point. Detailed material lives in `references/` — load a file only when you reach the step that needs it.

| File | Load when |
| --- | --- |
| `references/isolated-launch.md` | Launching IGV (Xvnc / xvfb-run / desktop launcher scripts). |
| `references/view-recipe.md` | Writing `prefs.properties` and the Session XML template; short- vs long-read settings. |
| `references/windows-and-coordinates.md` | Converting input coordinates and computing overview/detail windows. |
| `references/batch-commands.md` | Writing the batch `.igv` script; full command reference. |
| `references/igv-mcp.md` | Only if falling back to the official IGV MCP. |

---

## 1. Method ladder (try in this order)

Always start with the method that is known to work, move down only if it fails in the current environment.

1. **Proven: isolated IGV batch run** (default).
   - Launch IGV's own bundled `java` directly (not the `igv.sh` wrapper), with `-Duser.home=<tmp>` and `--igvDirectory <tmp>/igv`, and a pre-seeded `prefs.properties` containing `PORT_ENABLED=false`.
   - Headless Linux: provide the display with a **port-free `Xvnc`** (`-displayfd 3 -nolisten tcp -rfbport -1`). Desktop (macOS / Linux with a GUI): same isolation, no virtual display.
   - Tracks and their layout come from a **Session XML template**; the batch script loads it, then does `goto` / `region` / `snapshot` per locus, then `saveSession` and `exit`.
   - Never touches the user's `~/igv/`, `~/.igv/`, or port 60151; several such runs can execute in parallel.
2. **Simpler fallbacks.**
   - No `Xvnc`: same isolated launch under `xvfb-run`.
   - Isolated direct-`java` launch cannot be made to work: `igv.sh -b <script>` (still pass `--igvDirectory` if accepted), wrapped in `xvfb-run` when headless. Keep the same session template and batch script if possible.
3. **Complex last resort: official IGV MCP** (`igvteam/igv-mcp`) driving a live IGV — only if batch mode cannot run at all, or the user explicitly wants an interactive session. See `references/igv-mcp.md`.

---

## 2. Workflow

1. **Collect inputs**: reference (indexed FASTA or IGV genome ID), track files (with indexes), locus list, output directory (where the user/caller wants it), IGV installation path.
2. **Normalize coordinates** to IGV's 1-based inclusive `contig:start-end`, clamp to contig length, and compute windows (`references/windows-and-coordinates.md`):
   - Overview: `[max(1, start - 10000), min(contig_len, end + 10000)]`.
   - Detail: span `< 2 kb` → 2 kb window centred on the locus (highlight ≥ 2 bp); span `≥ 2 kb` → margin `min(max(100, 5% × span), 2000)` on each side.
3. **Write `prefs.properties`** (`references/view-recipe.md`): window bounds, `PORT_ENABLED=false`, enlarged fonts, alignment filters.
4. **Write the Session XML template** (`references/view-recipe.md`): one core alignment track with short track names, `CoverageTrack height="170"`, `AlignmentTrack displayMode="EXPANDED"` (+ `experimentType="THIRD_GEN"` for ONT/HiFi), `PanelLayout dividerFractions="0.04,0.95"`.
5. **Write the batch script** (`references/batch-commands.md`): load session → preferences → `snapshotDirectory` → `maxPanelHeight 860` → per locus (downsampling switch if needed, `region`, `goto`, `snapshot`) → `saveSession <out>/review_session.xml` → `exit`.
6. **Launch** with the highest method on the ladder that works (`references/isolated-launch.md`).
7. **Report** the PNG paths, the `review_session.xml` path, and the generated script/session/prefs files.

---

## 3. Defaults that make the screenshots readable

These values were tuned in practice for dense long-read data and are the default for all data types unless the user asks otherwise.

| Setting | Default | Why |
| --- | --- | --- |
| `IGV.Bounds` | `0,0,2200,1100` | Wide canvas; must be **strictly smaller** than the virtual screen (e.g. `Xvnc -geometry 3840x2400`) or IGV silently falls back to ~1150 px width. |
| Fonts | `DEFAULT_FONT_SIZE=14`, `SCALE_FONTS=true`, `FONT_SCALE_FACTOR=1.5` | Legible labels at full image size. |
| Tracks | One core alignment track, short names (`ONT Cov` / `ONT`) | Avoids vertical squeezing and wrapped names. |
| Coverage height | `170` px via Session XML | Batch commands cannot set coverage height. |
| Alignment display | `EXPANDED` | Thick, readable reads. |
| `maxPanelHeight` | `860` | Shows the top ~35–42 expanded reads without stretching the image; coverage still reflects 100 % of reads. |
| Normal loci | `SAM.DOWNSAMPLE_READS false`, `SAM.MAX_VISIBLE_RANGE 150` | True, unsampled depth. |
| Extreme loci (window > 120 kb, rDNA / collapsed repeats, tens of thousands of supplementary alignments) | `SAM.DOWNSAMPLE_READS true`, `SAM.MAX_LEVELS 40`, `SAM.MAX_VISIBLE_RANGE 600` | Prevents the Swing layout from hanging. |
| Image format | `.png` | `.svg` of dense long reads can exceed 100 MB and rasterizes very slowly. |

Long reads (ONT / PacBio HiFi) additionally use `experimentType="THIRD_GEN"`, `SAM.HIDE_SMALL_INDEL=true`, `SAM.SMALL_INDEL_BP_THRESHOLD=10`. Short reads (Illumina) drop those and may use `viewAsPairs` / `group pairOrientation` instead.

---

## 4. Rules that prevent silent failures

1. **Always end the batch script with `exit`**, otherwise IGV never terminates.
2. **`PORT_ENABLED=false` and bounds only take effect if they are in `<igvDirectory>/prefs.properties` before IGV starts** — copy the file there before launch; do not rely on `preference` batch commands for these.
3. **`IGV.Bounds` must be strictly smaller than the screen/virtual display.**
4. **`SAM.MAX_VISIBLE_RANGE` (kb) must exceed the widest window**, or only the coverage histogram is drawn.
5. **`-Dsun.java2d.uiScale=2` does not increase PNG resolution** in IGV 2.19 (snapshots use logical pixels); enlarge the canvas and fonts instead.
6. **Coordinates**: IGV `goto` / `region` take 1-based inclusive coordinates; convert from BED-style 0-based half-open (`start1 = start0 + 1`, `end1 = end0`). Contig names must match the reference `.fai` exactly (`chr1` ≠ `1`).
7. **Paths**: absolute, no spaces (batch commands are whitespace-delimited). Every BAM/CRAM/VCF/BED needs its index (`.bai`/`.csi`/`.crai`/`.tbi`) beside it; FASTA needs `.fai`.
8. **Filenames** should map back to the locus, e.g. `<locus_id>_<overview|detail>_<contig>_<start>_<end>.png`.
