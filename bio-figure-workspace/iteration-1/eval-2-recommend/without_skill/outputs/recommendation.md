# Plot Recommendation: expr.csv

## 1. What the data actually is

The file is long-form expression data with 300 rows, structured as:

| column | values |
|---|---|
| `sample` | 60 unique samples (`tumour_01..30`, `normal_01..30`) |
| `group` | 2 levels: `tumour`, `normal` (30 samples each, balanced) |
| `gene` | 5 genes: `BRCA1`, `TP53`, `MYC`, `EGFR`, `CDKN2A` |
| `expression` | continuous, ~2 to ~11 (looks log-transformed, e.g. log2(TPM+1) or VST/rlog counts) |

So the structure is: **5 genes x 2 groups x 30 replicates**, one expression value per (sample, gene). This is a classic small-panel differential-expression comparison, not a screen or a time course.

A quick visual scan of the values suggests real biological signal worth showing:

- `BRCA1`: tumour ~5-6 vs normal ~7-8  -> **down in tumour**
- `CDKN2A`: tumour ~3-4 vs normal ~5-6  -> **down in tumour** (consistent with a tumour-suppressor loss story)
- `MYC`: tumour ~7-8 vs normal ~5-6  -> **up in tumour** (oncogene)
- `EGFR`: tumour ~8-9 vs normal ~7-8  -> mildly up in tumour
- `TP53`: tumour ~9 vs normal ~9  -> roughly unchanged at the mRNA level

That mix of "up, down, unchanged" is exactly the kind of message a per-gene comparison plot is designed to communicate.

## 2. Recommended primary figure

**Grouped box plot (or violin) with overlaid jittered sample points, faceted/grouped by gene, coloured by group.**

Concretely:

- x-axis: `gene` (5 categories, ordered by effect size or by biological grouping: e.g. tumour suppressors `BRCA1`, `TP53`, `CDKN2A` then oncogenes `MYC`, `EGFR`)
- y-axis: `expression` (label it honestly, e.g. "Expression (log2)")
- fill/colour: `group` (`normal` vs `tumour`), two colour-blind-safe colours (e.g. a blue/orange or grey/red pair); keep the same group->colour mapping everywhere
- geometry per gene x group cell: box (median + IQR + whiskers) **plus** individual sample dots with horizontal jitter and partial transparency
- significance: above each gene, annotate a Wilcoxon rank-sum (Mann-Whitney) p-value or an adjusted p (BH across the 5 genes); show as `***`/`**`/`*`/ns with the numeric p in the legend or caption
- n: state `n = 30 per group` in the caption

### Why this plot

1. **It answers the actual question.** The natural question for this dataset is "which genes differ between tumour and normal, and by how much?" A grouped box+dot plot shows median, spread, **and every sample**, so the reader can see both the central tendency and whether the effect is driven by outliers — critical with only n=30.
2. **It respects the sample size.** With n=30/group, a bar-of-means with SEM hides the distribution and is widely discouraged for continuous data in this regime (the "bar charts considered harmful" critique). Box+jitter is the modern default in Nature/Cell-style figures.
3. **It scales to 5 genes cleanly.** 5 categories on the x-axis with paired group fills is readable in a single panel and fits a standard ~85 mm single-column width.
4. **It surfaces direction and magnitude in one glance.** BRCA1/CDKN2A down, MYC up, EGFR mildly up, TP53 flat — that whole story lands in one figure.
5. **It's statistically honest.** Per-gene Wilcoxon (or t-test if you check normality first) with BH correction across 5 genes is appropriate; annotating directly on the plot keeps stats and visuals together.

## 3. Recommended secondary / supplementary figures

In priority order:

1. **Heatmap of samples x genes**, z-scored per gene (row-scaled), with a top annotation bar for `group`. This shows whether `group` actually clusters the samples and whether any sample is an outlier. Use a diverging palette centered at 0 (e.g. blue-white-red). Cluster samples within group, or hierarchically across all samples to demonstrate group separation emerges from the data.
2. **PCA on the sample x gene matrix** (samples as points, coloured by group). With only 5 genes this is a "mini-PCA" and is really just a sanity check that the two groups separate; useful as a supplementary panel, not as the headline.
3. **Per-gene paired strip/violin plots, one small panel per gene** (faceted 1x5), if the box plot above feels too dense or if you want to give each gene equal visual weight in a supplement.

## 4. Plots to avoid here

- **Bar chart of group means with SEM error bars.** Hides distribution, exaggerates significance, and is increasingly rejected by reviewers for continuous data with this many replicates.
- **Pie chart / stacked bar.** Wrong data type.
- **Line plot connecting groups.** Implies an ordered/continuous x; `tumour` vs `normal` is categorical and unpaired (samples are not matched here — `tumour_01` is not paired with `normal_01`, so do not draw paired lines).
- **3D anything.**
- **Single big heatmap with no group annotation.** Wastes the most important variable.

## 5. Pre-plot checks worth doing first

Quick sanity items before committing to the figure, so the plot doesn't mislead:

- Confirm the expression scale (log2 vs linear) from whoever produced the file; the recommendation above assumes log-scale and labels accordingly.
- Check normality per gene per group (Shapiro-Wilk or just a QQ plot); if roughly normal, Welch's t-test is fine and gives a cleaner effect-size story (mean difference + 95% CI). If skewed or with outliers, stick with Wilcoxon.
- Multiple-testing correction across the 5 genes (Benjamini-Hochberg). With effects this large it won't change the conclusions, but it should still be reported.
- Decide gene order on the x-axis **before** plotting (by effect size, by p-value, or by biological category) and keep it consistent across all panels.

## 6. One-line summary

Plot a **grouped box-plus-jitter of `expression` by `gene`, split by `group` (tumour vs normal), with Wilcoxon p-values annotated per gene**, because that single figure shows the per-gene direction, magnitude, spread, and per-sample distribution of the tumour-vs-normal difference for all 5 genes at once — which is exactly the story this dataset is shaped to tell.
