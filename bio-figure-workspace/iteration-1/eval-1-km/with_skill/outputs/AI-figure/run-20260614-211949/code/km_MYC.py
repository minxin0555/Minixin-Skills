"""
Kaplan-Meier survival curve: high_MYC vs low_MYC.

Inputs : survival.csv with columns [patient_id, time, event, group]
Outputs: figures/km_MYC.pdf and figures/km_MYC.png (>= 600 dpi)

Stats  : KaplanMeierFitter for each group + two-sided log-rank test
         (lifelines.statistics.logrank_test). Median OS per group.
Style  : Nature-ish English Arial, single column ~3.35 in wide,
         censor ticks, at-risk table, log-rank p in top-right.
Palette: Okabe-Ito blue/orange (colorblind-safe two-class).

Dependencies: pandas, numpy, matplotlib, lifelines.
"""

from __future__ import annotations

import sys
from pathlib import Path

# ---- Dependency check (per skill: stop and report missing, do not silently
#      downgrade) ----------------------------------------------------------
_missing = []
try:
    import numpy as np
except Exception:
    _missing.append("numpy")
try:
    import pandas as pd
except Exception:
    _missing.append("pandas")
try:
    import matplotlib as mpl
    import matplotlib.pyplot as plt
except Exception:
    _missing.append("matplotlib")
try:
    from lifelines import KaplanMeierFitter
    from lifelines.statistics import logrank_test
except Exception:
    _missing.append("lifelines")

if _missing:
    print(
        "STOP: missing required Python package(s): "
        + ", ".join(_missing)
        + "\nInstall command (active env):\n"
        + f"  pip install {' '.join(_missing)}",
        file=sys.stderr,
    )
    sys.exit(2)

# ---- Global style (Nature-ish) -------------------------------------------
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "font.size": 7,
    "axes.titlesize": 8,
    "axes.labelsize": 7,
    "xtick.labelsize": 6,
    "ytick.labelsize": 6,
    "legend.fontsize": 6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "legend.frameon": False,
    "figure.dpi": 150,
})

# Okabe-Ito two-class (colorblind-safe): orange for high, blue for low.
COLORS = {
    "high_MYC": "#E69F00",  # orange
    "low_MYC":  "#0072B2",  # blue
}

# ---- I/O paths -----------------------------------------------------------
HERE = Path(__file__).resolve().parent          # .../code
RUN_ROOT = HERE.parent                          # .../run-<ts>
FIG_DIR = RUN_ROOT / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

DATA_PATH = Path(
    "/Users/minixin/Desktop/code/skills/bio-figure-workspace/"
    "iteration-1/test_data/survival.csv"
)

# ---- Read + sanity check -------------------------------------------------
df = pd.read_csv(DATA_PATH)
expected = {"patient_id", "time", "event", "group"}
missing_cols = expected - set(df.columns)
if missing_cols:
    raise ValueError(f"Missing columns in input: {missing_cols}")

# Coerce types defensively.
df["time"] = pd.to_numeric(df["time"], errors="raise")
df["event"] = pd.to_numeric(df["event"], errors="raise").astype(int)
df["group"] = df["group"].astype(str)

groups = ["high_MYC", "low_MYC"]
unknown = set(df["group"].unique()) - set(groups)
if unknown:
    raise ValueError(f"Unexpected groups in 'group' column: {unknown}")

print(f"shape={df.shape}, cols={list(df.columns)}")
print(df.head(3).to_string(index=False))
print("group sizes:")
print(df["group"].value_counts().to_string())

# ---- Stats: log-rank + medians ------------------------------------------
mask_hi = df["group"] == "high_MYC"
mask_lo = df["group"] == "low_MYC"

lr = logrank_test(
    df.loc[mask_hi, "time"], df.loc[mask_lo, "time"],
    event_observed_A=df.loc[mask_hi, "event"],
    event_observed_B=df.loc[mask_lo, "event"],
)
p_value = float(lr.p_value)
test_stat = float(lr.test_statistic)
print(f"log-rank chi2 = {test_stat:.4f}, p = {p_value:.4g}")

# Fit KMs (used both for the curves and median survival times).
kmfs: dict[str, KaplanMeierFitter] = {}
medians: dict[str, float] = {}
for g in groups:
    sub = df[df["group"] == g]
    kmf = KaplanMeierFitter(label=g)
    kmf.fit(durations=sub["time"], event_observed=sub["event"])
    kmfs[g] = kmf
    medians[g] = float(kmf.median_survival_time_)
print("median survival:", medians)


def _fmt_p(p: float) -> str:
    if p < 1e-4:
        return "p < 0.0001"
    if p < 0.001:
        return f"p = {p:.4f}"
    if p < 0.01:
        return f"p = {p:.3f}"
    return f"p = {p:.3f}"


# ---- At-risk table helper ------------------------------------------------
def numbers_at_risk(times: np.ndarray, df_g: pd.DataFrame) -> list[int]:
    """Number of patients still at risk at each tick time (time >= t)."""
    t_vals = df_g["time"].to_numpy()
    out = []
    for t in times:
        out.append(int(np.sum(t_vals >= t)))
    return out


# ---- Build figure --------------------------------------------------------
# Two stacked panels sharing x: top = KM curves, bottom = at-risk numbers.
fig = plt.figure(figsize=(3.6, 3.4))
gs = fig.add_gridspec(
    nrows=2, ncols=1, height_ratios=[4.0, 1.0], hspace=0.18,
)
ax = fig.add_subplot(gs[0, 0])
ax_tbl = fig.add_subplot(gs[1, 0], sharex=ax)

# X range: round up to next whole unit beyond max observed time.
t_max = float(df["time"].max())
x_upper = float(np.ceil(t_max / 5.0) * 5.0)
if x_upper <= t_max:
    x_upper += 5.0

# Plot KM curves with censor ticks; no per-curve CI band (keeps the
# two-group contrast crisp; can be re-enabled with ci_show=True).
for g in groups:
    kmf = kmfs[g]
    kmf.plot_survival_function(
        ax=ax,
        ci_show=False,
        show_censors=True,
        censor_styles={"marker": "|", "ms": 4, "mew": 0.8},
        color=COLORS[g],
        linewidth=1.4,
    )

ax.set_xlim(0, x_upper)
ax.set_ylim(0, 1.02)
ax.set_xlabel("Time (months)")
ax.set_ylabel("Survival probability")
ax.set_yticks(np.linspace(0, 1, 6))

# In-figure direct labels (two strata = legend is wasteful per skill).
# Place labels near the right end of each curve.
def _last_step(kmf: KaplanMeierFitter) -> tuple[float, float]:
    sf = kmf.survival_function_.iloc[:, 0]
    t_end = float(sf.index[-1])
    s_end = float(sf.iloc[-1])
    return t_end, s_end


# Suppress the default lifelines legend; we'll annotate inline.
leg = ax.get_legend()
if leg is not None:
    leg.remove()

for g in groups:
    t_end, s_end = _last_step(kmfs[g])
    ax.annotate(
        g.replace("_", " "),
        xy=(t_end, s_end),
        xytext=(4, 0),
        textcoords="offset points",
        ha="left", va="center",
        fontsize=6, color=COLORS[g],
    )

# Log-rank p in top-right of axes.
ax.text(
    0.97, 0.95, f"Log-rank {_fmt_p(p_value)}",
    transform=ax.transAxes, ha="right", va="top",
    fontsize=7,
    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.7),
)

# ---- At-risk numbers panel ----------------------------------------------
tick_times = np.linspace(0, x_upper, 7)  # 7 ticks: 0, ..., x_upper
ax.set_xticks(tick_times)
ax_tbl.set_xticks(tick_times)

# Strip the at-risk panel of axes furniture; we draw numbers as text.
for spine in ax_tbl.spines.values():
    spine.set_visible(False)
ax_tbl.tick_params(left=False, labelleft=False, bottom=False, labelbottom=False)
ax_tbl.set_xlim(0, x_upper)
ax_tbl.set_ylim(0, 1)

# Header.
ax_tbl.text(
    -0.005, 0.95, "No. at risk",
    transform=ax_tbl.transAxes, ha="right", va="top",
    fontsize=6, fontweight="bold",
)
row_ys = {"high_MYC": 0.55, "low_MYC": 0.15}
for g in groups:
    ax_tbl.text(
        -0.005, row_ys[g], g.replace("_", " "),
        transform=ax_tbl.transAxes, ha="right", va="center",
        fontsize=6, color=COLORS[g],
    )
    nars = numbers_at_risk(tick_times, df[df["group"] == g])
    for x, n in zip(tick_times, nars):
        ax_tbl.text(
            x, row_ys[g], str(n),
            ha="center", va="center", fontsize=6, color=COLORS[g],
        )

# Tighten layout; leave space at the left for the row labels.
fig.subplots_adjust(left=0.22, right=0.96, top=0.95, bottom=0.10)

# ---- Save ---------------------------------------------------------------
stem = "km_MYC"
pdf_path = FIG_DIR / f"{stem}.pdf"
png_path = FIG_DIR / f"{stem}.png"
fig.savefig(pdf_path, bbox_inches="tight")
fig.savefig(png_path, dpi=600, bbox_inches="tight")
plt.close(fig)

# Emit a small stats record next to the figure for the report.
stats_path = RUN_ROOT / "km_MYC_stats.txt"
with stats_path.open("w") as fh:
    fh.write(
        "Kaplan-Meier + log-rank: high_MYC vs low_MYC\n"
        f"n_high_MYC = {int(mask_hi.sum())}, "
        f"events_high_MYC = {int(df.loc[mask_hi, 'event'].sum())}\n"
        f"n_low_MYC  = {int(mask_lo.sum())}, "
        f"events_low_MYC  = {int(df.loc[mask_lo, 'event'].sum())}\n"
        f"median OS high_MYC = {medians['high_MYC']}\n"
        f"median OS low_MYC  = {medians['low_MYC']}\n"
        f"log-rank chi2 = {test_stat:.6f}\n"
        f"log-rank p    = {p_value:.6g}\n"
    )

print(f"Saved {pdf_path}")
print(f"Saved {png_path}")
print(f"Saved {stats_path}")
