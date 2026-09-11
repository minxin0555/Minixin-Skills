# bio-figure run — 20260614-211949

## Inputs
- Data: `/Users/minixin/Desktop/code/skills/bio-figure-workspace/iteration-1/test_data/survival.csv` (200 patients)
- Columns mapped (mode 0, unambiguous): `patient_id`, `time`, `event` (0/1), `group` (`high_MYC` / `low_MYC`)

## Mode and decisions
- Mode: 0 (direct single figure)
- Chart: Kaplan-Meier curve + log-rank (`chart-types-bio.md §III.9`)
- Palette: Okabe-Ito two-class — `high_MYC` = `#E69F00`, `low_MYC` = `#0072B2` (colorblind-safe)
- Style: Arial 7 pt, top/right spines off, `pdf.fonttype = 42`, single-column 3.6 × 3.4 in
- Layout: two stacked panels sharing x — KM curves (top) + at-risk count panel (bottom)
- Censor ticks via `show_censors=True`, `marker="|"`
- Direct in-figure labels at curve tails (skill prefers this over legend for 2 strata)

## Figure 1 — Kaplan-Meier survival curve (high_MYC vs low_MYC)

- **Conclusion:** Patients in the `high_MYC` subgroup have significantly shorter OS than the `low_MYC` subgroup (log-rank χ² = 14.67, **p = 1.3 × 10⁻⁴**; median OS = 11.37 vs 21.50 months; n = 83 vs 117). `[computed]`
- **Why this chart:** KM is the standard visual for right-censored survival with a categorical stratifier; it directly shows S(t) per stratum and supports a log-rank contrast.
- **Palette:** Okabe-Ito two-class; colorblind-safe.
- **Statistics:** `lifelines.KaplanMeierFitter` per group + two-sided `lifelines.statistics.logrank_test`. Censor ticks drawn on each curve; at-risk panel below.
- **Overlap check:** legend replaced by direct in-figure labels at right tail of each curve; log-rank annotation top-right with translucent white background.
- **Result:** `figures/km_MYC.png`
- **Files:** `figures/km_MYC.pdf` · `figures/km_MYC.png` (600 dpi) · **Code:** `code/km_MYC.py` · **Stats dump:** `km_MYC_stats.txt`

## Dependency status
- Base: `matplotlib`, `numpy`, `pandas` — present.
- Required for KM: `lifelines` — initially missing; script stopped with explicit `pip install lifelines` message (per skill's missing-package handling). After install, the run completed.
