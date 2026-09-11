# bio-figure run — 20260614-211946

## Inputs
- Data: `/Users/minixin/Desktop/code/skills/bio-figure-workspace/iteration-1/test_data/deg.csv` (3000 rows)
- Columns mapped (mode 0, unambiguous): `gene`, `log2FoldChange`, `pvalue`, `padj`
- Thresholds (defaults): `|log2FC| >= 1`, `padj < 0.05`

## Mode and decisions
- Mode: 0 (direct single figure)
- Chart: volcano (`chart-types-bio.md §I.1`)
- Palette: Okabe-Ito two-class (colorblind-safe) — `#0072B2` Down / `#E69F00` Up / `#BFBFBF` NS.
- Style: Arial 7 pt; top/right spines off; `pdf.fonttype = 42`; single-column ~3.6 in.
- Top-N labels: top 10 by combined rank `-log10(padj) * |log2FC|` among significant points.
- De-overlap: `adjustText` not installed → fixed-offset manual nudge with leader lines on the 10 top-10 labels.
- Legend placed outside axes (`bbox_to_anchor=(1.02, 1.0)`).

## Figure 1 — volcano plot (volcano_deg)

- **Conclusion:** At the default thresholds (`|log2FC| ≥ 1`, `padj < 0.05`), `deg.csv` contains **131 up-regulated and 115 down-regulated** genes against 2754 non-significant; the most extreme upregulated hit is `GENE02239` (log2FC ≈ 4.98, padj ≈ 6.3 × 10⁻¹⁰). `[computed]`
- **Why this chart:** pairs effect size + significance on one canvas — the standard visual for "is this gene both biologically and statistically different".
- **Palette:** Okabe-Ito two-class — colorblind-safe.
- **Statistics:** none recomputed; significance taken from the user-provided `padj`.
- **Overlap check:** legend placed outside axes; 10 top-rank labels repositioned via manual fixed-offset nudging (adjustText fallback).
- **Result:** `figures/volcano_deg.png`
- **Files:** `figures/volcano_deg.pdf` · `figures/volcano_deg.png` (600 dpi) · **Code:** `code/volcano_deg.py`

## Dependency status
- Base: `matplotlib`, `numpy`, `pandas`, `scipy`, `seaborn` — all present (verified by successful run).
- Optional `adjustText`: not installed; manual nudge fallback applied per `export-bio.md §4.2`.
