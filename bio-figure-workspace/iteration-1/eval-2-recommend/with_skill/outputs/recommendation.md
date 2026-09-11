# Recommendation for `expr.csv`

Mode A — recommend, with data. No figure drawn yet.

---

## 1. Column-mapping inference

Read `expr.csv` as a long-format tidy table (300 rows = 60 samples x 5 genes).

| Role | Column | Type | Notes |
|---|---|---|---|
| Sample identifier | `sample` | string | 60 unique IDs (`tumour_01..30`, `normal_01..30`) |
| Group / condition (two-class) | `group` | categorical | `tumour` (n=30) vs `normal` (n=30) |
| Gene identifier (5-level categorical) | `gene` | categorical | `BRCA1`, `TP53`, `MYC`, `EGFR`, `CDKN2A` |
| Measured value | `expression` | numeric | continuous, looks log-scale (range ~3-10), one value per (sample, gene) |

Mapping is unambiguous — no confirmation needed. The table is already in the canonical long format (`group`, `value`, plus a faceting key `gene`) expected by the box / violin and grouped-bar charts in the chart library.

Notes that shape the chart choice:
- 2-class comparison (`tumour` vs `normal`) — two-class palette applies.
- 5 genes — small-multiples / facet-friendly; also fine as a grouped axis.
- 30 samples per group per gene — well above the n where you must avoid hiding the distribution behind a single bar; box/violin is honest, bar-of-means is information-poor here.
- Values look already on a log scale (~3-10) — no further log transform needed.

---

## 2. Candidate conclusions (falsifiable, no invented numbers)

No statistical test has been run yet, so per the integrity guardrail these are written in question form. Once the user picks a chart, I will run the appropriate two-group test per gene with multiple-testing correction and rewrite each conclusion with the actual statistic.

**Candidate C1 (per-gene comparison, primary):**
> "This figure examines, for each of the five genes (`BRCA1`, `TP53`, `MYC`, `EGFR`, `CDKN2A`), whether expression differs between tumour and normal samples." `[question-form, no stats]`
>
> After plotting, this will be replaced with a per-gene claim of the shape: "Gene X is significantly up-/down-regulated in tumour vs normal (test = Mann-Whitney or t-test depending on normality; padj computed with BH across the 5 genes)." `[computed]`

**Candidate C2 (global structure, secondary):**
> "This figure examines whether the joint 5-gene expression profile separates tumour from normal samples." `[question-form, no stats]`
>
> After plotting (PCA), this will be replaced with: "PC1 explains XX% of variance and separates tumour from normal samples." `[computed]`

C1 is the more direct, paper-style conclusion for this table; C2 is a useful sanity check that the two groups are globally distinguishable.

---

## 3. Chart proposals

### Option 1 (recommended) — Box / violin + jittered points, faceted by gene, two-class colour (tumour vs normal)

- **Why this fits the data:** long-format `group` x `value` with a 5-level facet key is the textbook input for chart-types-bio §I.4 (Box / violin + jittered points). With n=30 per cell, the distribution shape matters (means alone can mislead if one group is skewed or bimodal); box+jitter shows median, IQR, tails, and every raw point. Faceting by gene (one small panel per gene, shared y) lets each gene be read independently and compared in shape.
- **Supports conclusion:** C1 (per-gene tumour vs normal).
- **Axes / scale plan:**
  - x = `group` (`normal`, `tumour`) — order normal first so "tumour vs normal" reads left-to-right consistently.
  - y = `expression` — linear (data already looks log-scaled); shared y across the 5 facets so magnitudes are comparable.
  - 5 facets in one row (single-column ≈ 85 mm is tight for 5 panels; I will use double-column ≈ 170 mm).
  - Significance: per-gene two-group test chosen by Shapiro normality + n (defaults to Mann-Whitney if either group fails normality), BH correction across the 5 genes, brackets + adjusted p (or stars with the test named in the caption).
- **Palette plan:** two-class, Okabe-Ito blue `#0072B2` (normal) / orange `#E69F00` (tumour) — colorblind-safe default. If you want a journal look, I can switch to NPG red/blue (`#E64B35` / `#4DBBD5`) and flag in the report that it is not colorblind-safe.

### Option 2 — PCA scatter on the 5-gene sample x gene matrix, coloured by group

- **Why this fits the data:** after pivoting long -> wide (`sample` x `gene`, 60 x 5), we have a numeric matrix suitable for PCA (chart-types-bio §II.5). Five features is small but enough for a 2D PC view; this answers a different, complementary question — global separability, not per-gene direction.
- **Supports conclusion:** C2 (global tumour-vs-normal structure).
- **Axes / scale plan:**
  - x = PC1 (% variance), y = PC2 (% variance); features z-scored before PCA (state this in caption).
  - Equal aspect; legend outside the axes.
- **Palette plan:** same two-class Okabe-Ito blue / orange as Option 1, so the two figures share a visual key if both are produced later.

---

## 4. Which one do you want?

Please pick one before I plot:

- **A.** Option 1 only — faceted box/violin + significance per gene (recommended; directly answers the per-gene question, which is what a 5-gene panel like this usually exists to argue).
- **B.** Option 2 only — PCA scatter (use this if your story is "tumour vs normal is globally separable", not gene-by-gene).
- **C.** Both (Option 1 as the primary, Option 2 as a companion sanity check).
- **D.** Something else — e.g. heatmap of z-scored expression with column annotation by group, or a grouped bar of means with brackets. Say the word and I will fit it to the same conclusion gate.

Also let me know:
- Palette preference: Okabe-Ito (default, colorblind-safe) or a journal palette (NPG / NEJM / Lancet / AAAS)?
- Violin or box for Option 1? (Default: box + jitter, since n=30 reads cleanly as a box; violin if you want distribution shape emphasised.)
