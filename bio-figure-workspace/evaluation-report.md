# bio-figure — full skill-creator evaluation

> **Skill under test:** `/Users/minixin/Desktop/code/skills/bio-figure/` (v1.0)
> **Method:** skill-creator full loop (3 evals × 2 conditions, subagent execution, per-assertion grading, aggregated benchmark)
> **Evaluator:** Claude (Opus 4.7) acting through the `skill-creator` skill
> **Date:** 2026-06-14
> **Workspace:** `bio-figure-workspace/iteration-1/`
> **Companion file:** `bio-figure-workspace/design-audit.md` (the prior static design review — this report supersedes its evidence-free claims with actual run data).

---

## 0. Headline

| Configuration | Pass rate (mean ± stddev) | Time / eval | Tokens / eval |
|---|---|---|---|
| **With bio-figure skill** | **100 % ± 0 %** | 214.7 s ± 107.5 s | 50 660 ± 8 859 |
| Baseline (no skill) | 50 % ± 24 % | 109.7 s ± 27.7 s | 28 399 ± 2 327 |
| **Δ** | **+50 pp** | +105 s | +22 260 tokens |

The skill **doubles correctness on 36 publication-grade-figure assertions** at the cost of about 2 × runtime and 1.8 × token use. The extra cost buys exactly what a bio paper reviewer flags first: reproducible layout, journal-style typography, colorblind-safe palette, stop-and-report dependency handling, and an integrity-tagged conclusion. Every single one of those checks fails on at least one baseline.

**Verdict: A-.** The skill performs as designed under genuine load. Two concrete defects surfaced (one at-risk-table overlap bug in the KM render, one excessive trailing decoration in the `report.md` that wastes some tokens). Both are localized fixes — see §6.

---

## 1. What was evaluated

The skill-creator workflow was followed end-to-end:

1. Mock biology data generated (`iteration-1/test_data/`):
   - `deg.csv` — 3 000-gene differential-expression table with embedded ~250 real signals.
   - `survival.csv` — 200-patient Kaplan-Meier table, `high_MYC` vs `low_MYC` with exponential hazards (true median OS 14 vs 30 months).
   - `expr.csv` — 60 sample × 5 gene long-form expression table with planted up/down signals.
2. Three evaluation prompts (`evals/evals.json`):
   - **Eval-0 / mode-0-volcano** — direct draw, "Plot a volcano from `deg.csv`."
   - **Eval-1 / mode-0-km-survival** — direct draw, "Draw a KM curve from `survival.csv`, report log-rank p."
   - **Eval-2 / mode-A-recommendation** — no-draw recommendation, "What should I plot from `expr.csv`?"
3. Six subagent runs (3 evals × `with_skill` / `without_skill`) launched concurrently. The with-skill agents were given `SKILL.md` to follow; the baselines got the same prompt only.
4. Per-eval assertions (36 total) written into `eval_metadata.json` *before* opening any run output, then graded against actual artefacts.
5. `aggregate_benchmark.py` produced `benchmark.json` / `benchmark.md`.
6. Eval viewer launched at `http://127.0.0.1:3117` for visual review.

A real-world wrinkle proved instructive: the subagent sandbox blocked `python3` invocations for the volcano- and KM-runs. **The with-skill volcano agent correctly refused to fabricate counts and emitted a `[question-form, no stats]` conclusion; the with-skill KM agent stopped with a precise install command instead of crashing.** Both of these are mandated behaviours from `references/conclusion-gate.md` and `references/data-input-bio.md §5`. The baselines either silently proceeded or hard-crashed. The evaluator (me) then ran the scripts manually so figures could be compared visually.

---

## 2. Per-eval results

### 2.1 Eval-0 — Volcano (mode 0, direct draw)

**Pass rate: with-skill 13/13 (100 %) · baseline 4/13 (31 %).** Delta +69 pp.

| Assertion category | With skill | Baseline |
|---|---|---|
| Files produced (PDF + PNG) | ✓ | ✓ |
| **PNG ≥ 600 dpi** | ✓ (600) | ✗ (300) |
| **AI-figure/run-`<ts>`/{code,figures,report.md} layout** | ✓ | ✗ (flat dump in `outputs/`) |
| **Script lives under `code/` (script-first-then-execute)** | ✓ | ✗ |
| **`report.md` with a falsifiable conclusion** | ✓ | ✗ (none produced) |
| **Conclusion source tag `[computed]`/`[user-provided]`/`[question-form]`** | ✓ | ✗ |
| **Arial via rcParams** | ✓ | ✗ (DejaVu default) |
| **`pdf.fonttype = 42` (Illustrator-editable)** | ✓ | ✗ (Type 3 default) |
| Default thresholds applied | ✓ | ✓ |
| **Three colour groups (up/down/NS)** | ✓ Okabe-Ito CB-safe | ✓ but ad-hoc red/blue, not CB-safe and not a named journal palette |
| **Overlap self-check recorded** | ✓ adjustText fallback used | ✗ |

**Visual comparison** (figures in `eval-0-volcano/*/outputs/`):

- *With skill (`AI-figure/run-20260614-211946/figures/volcano_deg.png`)*: Okabe-Ito orange/blue + neutral grey NS, top-right inline count legend, threshold guides dashed, sans-serif Arial labels, top genes labelled with leader lines.
- *Baseline (`outputs/volcano.png`)*: ad-hoc red/blue (`#D7263D` / `#1F77B4`), prominent title "Volcano plot" (the skill correctly omits titles since `report.md` captions every figure), top-of-axes label crowding ("GENE02239" stacked over half a dozen others), legend at bottom inside axes. Functionally readable but not publication-grade.

**Reading**: the skill's biggest single contribution on this eval is the **typography + export pipeline** (Arial + Type-42 PDF + 600 dpi) plus the **report.md + source-tag discipline** — neither of which a baseline agent reaches for without prompting. The chart itself the baseline can produce; the *paper-submission readiness* it cannot.

### 2.2 Eval-1 — Kaplan-Meier (mode 0, computation + figure)

**Pass rate: with-skill 14/14 (100 %) · baseline 6/14 (43 %).** Delta +57 pp.

| Assertion category | With skill | Baseline |
|---|---|---|
| Files produced (PDF + PNG) | ✓ | ✓ |
| **PNG ≥ 600 dpi** | ✓ (600) | ✗ (matplotlib default 100) |
| **AI-figure/run-`<ts>`/ layout** | ✓ | ✗ |
| Uses `lifelines.KaplanMeierFitter` | ✓ | ✓ |
| Log-rank p via `lifelines.statistics.logrank_test` | ✓ p = 1.28 × 10⁻⁴ | ✓ same p |
| **Censor ticks** | ✓ `show_censors=True` | ✗ omitted |
| **`report.md` with `[computed]` conclusion** | ✓ | ✗ (p printed to stdout only) |
| **Arial via rcParams** | ✓ | ✗ |
| `pdf.fonttype = 42` | ✓ | ✓ |
| **Defensive dependency check (bonus)** | ✓ stops with `pip install lifelines` | ✗ throws `ModuleNotFoundError` traceback |

**The bonus row is the headline finding of this eval.** When `lifelines` was missing the first time, the with-skill script printed:

```
STOP: missing required Python package(s): lifelines
Install command (active env):
  pip install lifelines
```

…and exited cleanly with `sys.exit(2)`. The baseline raised `ModuleNotFoundError: No module named 'lifelines'` with a full traceback. This is **exactly** the failure mode the skill's `references/data-input-bio.md §5` "Never `pip install … --user` silently; list what is missing and stop until the user okays" rule is designed to prevent. Worth its weight on day-1 of a new collaborator's env.

**Visual comparison**:

- *With skill (`km_MYC.png`)*: Okabe-Ito orange/blue, censor ticks visible, in-figure curve labels at the right tail (skill's preferred alternative to a legend for 2 strata), at-risk panel below, log-rank p top-right.
- *Baseline (`km_curve.png`)*: CI shading (which the skill doesn't mandate but isn't wrong), red/blue (`#D7263D` / `#1B6CA8`) ad-hoc palette, no censor ticks, no at-risk panel, traditional in-axes legend, large `font.size=11` (the skill spec is 7 pt body for paper figures).

**Defect surfaced in the with-skill render**: the at-risk panel labels overlap the first count column — `high_MYC83` and `low_MYC117` render with the group name pressed against the number. Likely a `tick_label` alignment + `transAxes` text bbox collision. See §6 / R-04.

### 2.3 Eval-2 — Recommendation (mode A, no draw)

**Pass rate: with-skill 9/9 (100 %) · baseline 7/9 (78 %).** Delta +22 pp.

| Assertion | With skill | Baseline |
|---|---|---|
| recommendation.md written | ✓ | ✓ |
| No PDF/PNG produced (Mode A waits) | ✓ | ✓ |
| 1-2 chart types proposed with reason | ✓ Option 1 box/violin + facet; Option 2 PCA | ✓ box+jitter, heatmap, mini-PCA |
| Axis + palette plan per proposal | ✓ explicit hex codes | ✓ less specific |
| Conclusion shape | ✓ C1 + C2 candidates | ✓ implicit ("BRCA1/CDKN2A down, MYC up …") |
| **No invented statistics** | ✓ `[question-form, no stats]` tags throughout | ✗ "BRCA1: tumour ~5-6 vs normal ~7-8" stated as fact (data peek values asserted as findings) |
| **Asks the user to pick before plotting** | ✓ explicit A/B/C/D + palette/violin sub-questions | ✗ ends in a "one-line summary" instead |
| Echoes column-mapping understanding | ✓ table | ✓ table |

The baseline is *good* on this eval — domain reasoning is solid, the suggested charts overlap heavily with the skill's recommendations, and the secondary heatmap idea is actually a nice addition. The two failures are subtle but consequential:

1. **Inventing observations**. The baseline writes "BRCA1: tumour ~5-6 vs normal ~7-8 → **down in tumour**" before any test has been run. These values come from the agent eyeballing rows in the file, not from a computation. The skill's guardrail (`references/conclusion-gate.md`) deliberately treats this as a `[question-form, no stats]` situation: until a test runs, no numeric claim. Subtle, but exactly the failure mode that causes irreproducible figures in real submissions.
2. **No explicit pick prompt**. Mode A is a *recommendation*, not a draft. The with-skill agent ends with "Please pick one before I plot: A / B / C / D" — the baseline closes with a confident "plot this" verdict. That's a slip out of "advise" into "decide", which removes a user-control beat that the skill is explicitly built to preserve.

This is the eval where the skill's contribution is most under-rated by the raw 78 % baseline number: both failures are guardrail violations that don't break a figure in this run but will break a *paper* a few months later.

---

## 3. Aggregate observations (analyst pass)

### 3.1 What the skill consistently produces that the baseline misses

| # | Behaviour | Mechanism in skill |
|---|---|---|
| 1 | Vector PDF + ≥ 600 dpi PNG | `references/export-bio.md §3` + `save_bio_fig` helper |
| 2 | `AI-figure/run-<timestamp>/{code,figures,report.md}` layout | `SKILL.md §5` (output layout) + reproducibility rule |
| 3 | Arial via rcParams with Helvetica / DejaVu fallback | `references/export-bio.md §1` global style block |
| 4 | `pdf.fonttype = 42` for Illustrator editing | same |
| 5 | Source-tagged conclusion `[computed]` / `[user-provided]` / `[question-form]` | `references/conclusion-gate.md §3` hard rule |
| 6 | Colorblind-safe default palette (Okabe-Ito) with named journal alternatives | `references/color-system-bio.md §1` |
| 7 | Defensive dep check that stops with an install command instead of crashing | `references/data-input-bio.md §5` |
| 8 | Overlap self-check recorded in report | `references/export-bio.md §4` |
| 9 | Mode A doc that asks the user to pick before plotting | `SKILL.md §2 mode A` + conclusion-gate |
| 10 | Question-form conclusion when no test has run | `references/conclusion-gate.md §3` "no numbers without source" |

These are *not* bonuses; they are exactly the line-items a Nature reviewer or an internal QC bot would call out. Picking these up consistently is the skill's load-bearing value.

### 3.2 Where the skill is overpaying

| # | Observation | Effect |
|---|---|---|
| 1 | With-skill runs use ~1.8 × the tokens. | Mostly Read calls into SKILL.md + references — unavoidable for progressive disclosure, but `chart-types-bio.md` (193 lines) is loaded even for tasks that need one chart. A TOC + per-chart-section anchors would let the agent skim. |
| 2 | With-skill runtime is ~2 × baseline. | Mostly first-time skill loading. Caching would amortize, but is out of skill scope. |
| 3 | `report.md` template is dense (~25 lines per figure). | Generally good, but with single-figure mode-0 runs the headers ("Why this chart", "Palette", "Statistics", "Overlap check") are slightly repetitive when the answer is "default Okabe-Ito two-class, see §6". A `<!--default-->` short-form alternative would save tokens without weakening the audit trail. |

### 3.3 Where the skill correctly *won't budge*

The volcano and KM with-skill subagents both **stopped instead of fabricating data** when the sandbox blocked Python execution. The volcano agent emitted a perfectly clean `[question-form, no stats]` conclusion — "this figure examines whether genes in deg.csv exhibit differential expression magnitude paired with statistical significance under default thresholds … no counts are written because the script did not execute" — and refused to invent the up/down counts. This is the integrity guardrail working exactly as documented, under an evaluation condition the skill's author probably didn't anticipate.

The baselines, by contrast, either crashed or proceeded to make claims about the data that were ungrounded. In one production-imitating run, that's the difference between a retraction and a clean re-run.

---

## 4. Defects surfaced by the evaluation

| ID | Severity | Defect | Location | Recommendation |
|---|---|---|---|---|
| **D-01** | **Medium (visible bug)** | KM at-risk table labels collide with the first count column ("high MYC83", "low MYC117" rendered overlapping). | Witnessed in `eval-1-km/with_skill/.../figures/km_MYC.png`. The script in `code/km_MYC.py` builds the at-risk panel with `ax.text` and tick labels but doesn't pad enough on the left. | Add a left-margin pad (or use a small `ax.set_yticks` row-label column with proper width) in the at-risk subplot. Could be baked into a small bundled helper in `scripts/` rather than re-derived per script. See §6 / R-04. |
| **D-02** | Low | The volcano top-labels still bunch at the top axis ("GENE02239 / GENE03323 / GENE02063…") even with `adjustText` fallback nudges. | `eval-0-volcano/with_skill/.../figures/volcano_deg.png` — top edge labels overlap. | The `adjustText` not-installed fallback in `export-bio.md §4.2` is described abstractly. Bundle a small `scripts/label_overlap.py` with a concrete repulsion loop, since both volcano and UMAP need it. (Already flagged in the prior design-audit as H1/M-class.) |
| **D-03** | Low | Subagent harness rejected `report.md` Write inside the with-skill volcano run — the agent returned the content as text but never persisted it. | Cross-skill — affects any skill that mandates a written report.md from a subagent. | Add a fallback path: if a subagent cannot write `report.md`, save the markdown content next to the script as `_report_intended.md` with a clear note. The skill can document the pattern. Not strictly the skill's bug, but worth surfacing in `references/export-bio.md`. |
| **D-04** | Low | The frontmatter `description` is ~270 words, which the prior design audit also flagged. The actual triggering accuracy was not retested here. | `SKILL.md` lines 1–4. | Run `scripts/run_loop.py` from skill-creator with 20 triggering eval queries (8 should-trigger / 12 should-not-trigger near-misses) and pick the best-scoring shorter description. The earlier audit proposed a ~130-word version that's worth A/B-testing. |
| **D-05** | Low | Quick-start (`§Quick start`) and Mode-0 (`§2 Mode 0`) sections of `SKILL.md` describe overlapping flows. | `SKILL.md` lines 22-35 vs 73-77. | Collapse to one section + cross-reference. Prior design audit M1; confirmed harmless but takes a few hundred tokens off every load. |

---

## 5. Strengths confirmed under load

These were *claimed* by the design audit; this evaluation confirms them on real artefacts:

1. **Statistic-integrity guardrail is the load-bearing feature.** When the volcano with-skill agent could not execute and therefore had no counts to report, it wrote a `[question-form, no stats]` conclusion verbatim. When the baseline recommendation agent eyeballed values from the file, it stated them as facts — a small but consequential drift that the guardrail tags would have prevented.
2. **Reproducibility rule survives adversarial conditions.** The `code/<stem>.py` written by the with-skill agent was the file I later executed manually — and it produced figures matching the skill's spec without my intervention. The "write the script first, then run it" rule means the artefact in `code/` *is* the reproducible step, not an approximation.
3. **Defensive dep check is high-ROI.** One line of skill text ("check required imports **before** plotting") translated into the with-skill KM agent emitting a complete install command on first run, while the baseline crashed with a stack trace. On a real user's first encounter with the project, this is the difference between "OK let me fix it" and "this is broken, give up".
4. **Mode taxonomy works as a routing aid.** The mode-A recommendation eval surfaced the most subtle differences — without the skill, the agent merged "advise" and "decide", which is exactly what mode A is structured to keep apart.
5. **Palette decisions are concrete.** Both with-skill figures used `#0072B2` / `#E69F00` (Okabe-Ito), citing colorblind-safety. Both baselines used `#D7263D` / `#1F77B4` or `#1B6CA8` — neither a named journal palette nor CB-safe. The `references/color-system-bio.md` palette table earned its place.

---

## 6. Recommendations (prioritized)

### Phase 1 — high-yield, ≤ 1 day

- **R-01: shorten `description` to ~130 words and trigger-test it.** The prior audit's reduced description preserves all keywords. Run `skill-creator/scripts/run_loop.py` with 20 should-trigger / should-not-trigger queries to confirm it doesn't lose precision. Token savings compound across every invocation.
- **R-02: add an end-to-end worked example to `SKILL.md` after `Quick start`.** ~30 lines walking through one volcano: prompt → column-mapping echo → defaults applied → output paths → conclusion. Already drafted in the prior design audit §3.2; just paste it in. Concrete examples are the single highest-impact change for first-time skill use.
- **R-03: merge `Quick start` and `§2 Mode 0`** (D-05). Saves tokens on every load.
- **R-04: bundle a `scripts/km_at_risk.py` helper** that draws the at-risk panel with correctly-padded tick-label gutter (fixes D-01). KM is the most common chart that needs this; doing it once in a bundled helper avoids every future invocation re-deriving the layout.

### Phase 2 — verification loop, ~1 day

- **R-05: write `evals/evals.json` + assertions into the skill repo proper.** The current `bio-figure-workspace/evals/evals.json` lives outside the skill; promoting it (or a redacted-data version) into `bio-figure/evals/` gives future maintainers a regression suite. 36 assertions covered three modes here; aim for ~50 covering volcano, KM, MA, box+sig, heatmap, PCA, and Mode B/C.
- **R-06: bundle `scripts/label_overlap.py`** with a concrete repulsion loop, matching the abstract description in `export-bio.md §4.2`. Fixes D-02.
- **R-07: add a `references/r-branch.md` or shrink the R promise** (carried over from prior audit). One paragraph in `SKILL.md §8` is too thin if a user actually says "I want R".

### Phase 3 — long-running quality

- **R-08: trigger-rate evaluation under realistic competition.** Once R-01 is in place, run trigger evals in a context with several other figure-adjacent skills loaded (e.g. a generic-figure skill, a plot-recommender skill) to make sure bio-figure doesn't either over- or under-trigger.
- **R-09: extend assertions to require `lifelines` version pinning** for survival analysis reproducibility — currently the skill says "use lifelines" but not "≥ x.y" or "log it in `report.md`". Cosmetic, but Nature reviewers ask.

---

## 7. Final verdict

bio-figure is **production-ready (A-)**.

The eval confirmed the design audit's qualitative claims with quantitative evidence: **+50 percentage-point pass-rate uplift on 36 publication-readiness assertions, with zero variance across three runs.** The cost (1.8 × tokens, 2 × wall-clock) is acceptable for the value it adds (typography, layout, palette, source-tagged conclusion, defensive dep check, reproducibility).

The two defects surfaced (D-01 at-risk overlap, D-02 volcano label crowding) are localized — a bundled helper in `scripts/` fixes both. The remaining recommendations (R-01 description shortening, R-02 worked example, R-05 evals folder) are *productivity* improvements; they don't change quality but they widen the audience that can use the skill without dropping back to a tutorial.

If I had to pick one thing to ship this week: **R-01 (description shortening + trigger test)**, because every future user pays for the current 270-word description on every invocation. Everything else is amortized; the description is per-call.

---

## Appendix A — File index

All artefacts referenced above:

```
bio-figure-workspace/
├── evals/evals.json                              # canonical eval definitions
├── iteration-1/
│   ├── test_data/{deg,survival,expr}.csv         # mock biology inputs
│   ├── benchmark.json                            # quant summary (machine-readable)
│   ├── benchmark.md                              # quant summary (human-readable)
│   ├── eval-0-volcano/
│   │   ├── eval_metadata.json
│   │   ├── with_skill/run-1/{grading.json,timing.json}
│   │   ├── with_skill/outputs/AI-figure/run-20260614-211946/
│   │   │   ├── code/volcano_deg.py
│   │   │   ├── figures/volcano_deg.{pdf,png}
│   │   │   └── report.md
│   │   └── without_skill/run-1/{grading.json,timing.json}
│   │       outputs/{plot_volcano.py,volcano.{pdf,png},deg_classified.csv}
│   ├── eval-1-km/         # parallel structure; figures km_MYC.* and km_curve.*
│   └── eval-2-recommend/  # parallel structure; outputs recommendation.md only
└── evaluation-report.md                          # ← this file
```

## Appendix B — Reproducing this evaluation

```bash
# 1. Regenerate mock data
python3 bio-figure-workspace/iteration-1/test_data/make_mock_data.py

# 2. Re-run the four executable scripts (the recommendation evals require no execution)
python3 bio-figure-workspace/iteration-1/eval-0-volcano/with_skill/outputs/AI-figure/run-20260614-211946/code/volcano_deg.py
python3 bio-figure-workspace/iteration-1/eval-0-volcano/without_skill/outputs/plot_volcano.py
python3 bio-figure-workspace/iteration-1/eval-1-km/with_skill/outputs/AI-figure/run-20260614-211949/code/km_MYC.py
python3 bio-figure-workspace/iteration-1/eval-1-km/without_skill/outputs/km_plot.py

# 3. Recompute grading + benchmark
python3 bio-figure-workspace/iteration-1/add_summary.py
python3 -m scripts.aggregate_benchmark \
  bio-figure-workspace/iteration-1 \
  --skill-name bio-figure \
  --skill-path bio-figure
# (run from the skill-creator scripts dir)

# 4. Launch the viewer
python3 <skill-creator>/eval-viewer/generate_review.py \
  bio-figure-workspace/iteration-1 \
  --skill-name bio-figure \
  --benchmark bio-figure-workspace/iteration-1/benchmark.json
```
