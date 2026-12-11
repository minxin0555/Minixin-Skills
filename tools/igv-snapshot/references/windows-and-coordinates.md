# Coordinates and two-scale windows

## 1. Input hygiene

- Reference: `.fa`/`.fasta` + `.fai` (or an IGV genome ID such as `hg38`).
- Alignments: `.bam` + `.bai`/`.csi`, or `.cram` + `.crai`.
- Other tracks: `.vcf.gz` + `.tbi`, `.bed.gz` + `.tbi` (plain `.bed` is fine), `.bw`/`.bigWig`, `.bedgraph`, `.tdf`.
- Contig names in the locus list, the `.fai`, and the track headers must match exactly (`chr1` vs `1`); a mismatch gives a blank view without an error.
- Use absolute paths without spaces.

## 2. Coordinate conventions

- IGV `goto contig:start-end` and `region contig start end` take **1-based, inclusive** coordinates.
- From 0-based half-open sources (BED, PAF, many TSVs): `start1 = start0 + 1`, `end1 = end0`. A 0-length point (`start0 == end0`) becomes the single base `start1 = end1 = start0 + 1`; the detail rule below expands it.
- Clamp every window to `[1, contig_len]` using the `.fai` (column 2 = length).
- Note: in a saved session XML, `<Region start=...>` is stored 0-based (`start1 - 1`) and `end` as-is; let IGV write it via `saveSession` rather than hand-editing.

## 3. Window rules

Every locus gets two snapshots: an overview and a detail view. ROI = the locus interval `[roi_start, roi_end]` (1-based), `span = roi_end - roi_start + 1`.

**Overview (±10 kb)**

```
[max(1, roi_start - 10000), min(contig_len, roi_end + 10000)]
```

**Detail** — avoids two failure modes:

- **Tiny / single-base breakpoint (`span < 2 kb`)**: expand to a 2 kb window centred on the ROI (centre ± 1 kb). The `region` highlight must span at least **2 bp** so a clear vertical marker is drawn.
- **Large interval (`span ≥ 2 kb`)**: margin on each side = `min(max(100, 5% × span), 2000)`. The 2 kb **cap is mandatory**: without it, a 300 kb interval would get 15 kb margins, wider than the ±10 kb overview.

If clamping at a contig end shortens a window, shift it inward to keep the intended width when the contig is long enough.

## 4. Helper (Python)

```python
import math

def read_fai(fai_path):
    with open(fai_path) as fh:
        return {f[0]: int(f[1]) for f in (line.split("\t") for line in fh)}

def _clamp(start, end, contig_len):
    """Clamp to [1, contig_len], shifting inward to keep the width when possible."""
    width = end - start
    if start < 1:
        start, end = 1, 1 + width
    if end > contig_len:
        start, end = contig_len - width, contig_len
    return max(1, start), min(contig_len, end)

def windows(contig, roi_start, roi_end, contig_len, zero_based=False):
    """Return (overview, detail, highlight) as 1-based inclusive (contig, start, end)."""
    if zero_based:                       # BED-style [start0, end0)
        roi_start, roi_end = roi_start + 1, max(roi_end, roi_start + 1)
    span = roi_end - roi_start + 1

    overview = (contig, max(1, roi_start - 10000), min(contig_len, roi_end + 10000))

    if span < 2000:
        centre = (roi_start + roi_end) // 2
        d_start, d_end = _clamp(centre - 1000, centre + 1000, contig_len)
    else:
        margin = min(max(100, math.ceil(0.05 * span)), 2000)
        d_start, d_end = _clamp(roi_start - margin, roi_end + margin, contig_len)
    detail = (contig, d_start, d_end)

    h_end = max(roi_end, roi_start + 1)  # highlight at least 2 bp
    highlight = (contig, roi_start, min(contig_len, h_end))
    return overview, detail, highlight
```

## 5. Naming

Use filenames that map back to the locus and scale, for example:

```
<locus_id>_overview_<contig>_<start>_<end>.png
<locus_id>_detail_<contig>_<start>_<end>.png
```
