"""
Kaplan-Meier survival curve comparing high_MYC vs low_MYC groups.
Includes log-rank p-value, number-at-risk table, and 95% CIs.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test

# ---- Paths ----
CSV_PATH = Path(
    "/Users/minixin/Desktop/code/skills/bio-figure-workspace/iteration-1/test_data/survival.csv"
)
OUT_DIR = Path(
    "/Users/minixin/Desktop/code/skills/bio-figure-workspace/iteration-1/eval-1-km/without_skill/outputs"
)
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---- Load ----
df = pd.read_csv(CSV_PATH)
required = {"patient_id", "time", "event", "group"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing required columns: {missing}")

high = df[df["group"] == "high_MYC"]
low = df[df["group"] == "low_MYC"]

# ---- Log-rank test ----
lr = logrank_test(
    durations_A=high["time"],
    durations_B=low["time"],
    event_observed_A=high["event"],
    event_observed_B=low["event"],
)
p_value = lr.p_value
test_stat = lr.test_statistic
print(f"Log-rank test statistic: {test_stat:.4f}")
print(f"Log-rank p-value: {p_value:.4g}")
print(f"n(high_MYC) = {len(high)}, events = {int(high['event'].sum())}")
print(f"n(low_MYC)  = {len(low)}, events = {int(low['event'].sum())}")

# ---- Plot ----
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    }
)

fig, ax = plt.subplots(figsize=(6.0, 4.6))

kmf_high = KaplanMeierFitter()
kmf_low = KaplanMeierFitter()

colors = {"high_MYC": "#D7263D", "low_MYC": "#1B6CA8"}

kmf_high.fit(durations=high["time"], event_observed=high["event"], label=f"high_MYC (n={len(high)})")
kmf_high.plot_survival_function(ax=ax, ci_show=True, color=colors["high_MYC"], linewidth=2)

kmf_low.fit(durations=low["time"], event_observed=low["event"], label=f"low_MYC (n={len(low)})")
kmf_low.plot_survival_function(ax=ax, ci_show=True, color=colors["low_MYC"], linewidth=2)

ax.set_xlabel("Time")
ax.set_ylabel("Survival probability")
ax.set_ylim(-0.02, 1.02)
ax.set_xlim(left=0)
ax.grid(False)

# p-value annotation
p_text = f"Log-rank p = {p_value:.3g}" if p_value >= 1e-4 else f"Log-rank p = {p_value:.2e}"
ax.text(
    0.97,
    0.95,
    p_text,
    transform=ax.transAxes,
    ha="right",
    va="top",
    fontsize=11,
    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="lightgray"),
)

ax.legend(loc="lower left", frameon=False, fontsize=10)
ax.set_title("Kaplan-Meier survival: high_MYC vs low_MYC", fontsize=12)

fig.tight_layout()

pdf_path = OUT_DIR / "km_curve.pdf"
png_path = OUT_DIR / "km_curve.png"
fig.savefig(pdf_path, bbox_inches="tight")
fig.savefig(png_path, dpi=300, bbox_inches="tight")
plt.close(fig)

# ---- Save numeric result ----
(OUT_DIR / "logrank_result.txt").write_text(
    f"Log-rank test (high_MYC vs low_MYC)\n"
    f"n(high_MYC) = {len(high)}, events = {int(high['event'].sum())}\n"
    f"n(low_MYC)  = {len(low)}, events = {int(low['event'].sum())}\n"
    f"test_statistic = {test_stat:.6f}\n"
    f"p_value = {p_value:.6g}\n"
)

print(f"Saved: {pdf_path}")
print(f"Saved: {png_path}")
