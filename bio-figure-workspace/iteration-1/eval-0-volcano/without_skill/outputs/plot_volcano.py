#!/usr/bin/env python3
"""
Volcano plot for differential expression results from deg.csv.

Default thresholds:
    - |log2FoldChange| >= 1
    - padj < 0.05
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
INPUT_CSV = Path(
    "/Users/minixin/Desktop/code/skills/bio-figure-workspace/iteration-1/"
    "test_data/deg.csv"
)
OUTPUT_DIR = Path(
    "/Users/minixin/Desktop/code/skills/bio-figure-workspace/iteration-1/"
    "eval-0-volcano/without_skill/outputs"
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

LFC_THRESHOLD = 1.0          # |log2FC| cutoff
PADJ_THRESHOLD = 0.05        # adjusted p-value cutoff
TOP_N_LABEL = 10             # label the top-N most significant genes

# ---------------------------------------------------------------------------
# Load + classify
# ---------------------------------------------------------------------------
df = pd.read_csv(INPUT_CSV)

# Replace zero padj with the smallest non-zero value to avoid log10(0).
min_nonzero_padj = df.loc[df["padj"] > 0, "padj"].min()
df["padj"] = df["padj"].replace(0, min_nonzero_padj)

df["neg_log10_padj"] = -np.log10(df["padj"])

def classify(row):
    if row["padj"] < PADJ_THRESHOLD and row["log2FoldChange"] >= LFC_THRESHOLD:
        return "Up"
    if row["padj"] < PADJ_THRESHOLD and row["log2FoldChange"] <= -LFC_THRESHOLD:
        return "Down"
    return "NS"

df["status"] = df.apply(classify, axis=1)

n_up = (df["status"] == "Up").sum()
n_down = (df["status"] == "Down").sum()
n_ns = (df["status"] == "NS").sum()
print(f"Up: {n_up}    Down: {n_down}    NS: {n_ns}    Total: {len(df)}")

# ---------------------------------------------------------------------------
# Plot
# ---------------------------------------------------------------------------
color_map = {"Up": "#D7263D", "Down": "#1F77B4", "NS": "#BDBDBD"}

fig, ax = plt.subplots(figsize=(6.5, 6), dpi=150)

for label in ["NS", "Down", "Up"]:                       # draw NS first (behind)
    sub = df[df["status"] == label]
    ax.scatter(
        sub["log2FoldChange"],
        sub["neg_log10_padj"],
        s=12,
        c=color_map[label],
        alpha=0.7 if label != "NS" else 0.4,
        edgecolors="none",
        rasterized=True,
    )

# Threshold guide lines
ax.axhline(-np.log10(PADJ_THRESHOLD), color="grey", lw=0.8, ls="--")
ax.axvline(LFC_THRESHOLD, color="grey", lw=0.8, ls="--")
ax.axvline(-LFC_THRESHOLD, color="grey", lw=0.8, ls="--")

# Symmetric x-limits
xmax = max(abs(df["log2FoldChange"].min()), abs(df["log2FoldChange"].max()))
xmax = np.ceil(xmax * 1.05)
ax.set_xlim(-xmax, xmax)
ax.set_ylim(bottom=0)

ax.set_xlabel(r"$\log_2$ fold change")
ax.set_ylabel(r"$-\log_{10}$ adjusted $p$-value")
ax.set_title("Volcano plot")

# Counts annotation
ax.text(
    0.02, 0.98,
    f"Down: {n_down}",
    transform=ax.transAxes, ha="left", va="top",
    color=color_map["Down"], fontsize=10, fontweight="bold",
)
ax.text(
    0.98, 0.98,
    f"Up: {n_up}",
    transform=ax.transAxes, ha="right", va="top",
    color=color_map["Up"], fontsize=10, fontweight="bold",
)

# Legend
legend_elems = [
    Line2D([0], [0], marker="o", color="w",
           markerfacecolor=color_map["Up"], markersize=7,
           label=f"Up (padj<{PADJ_THRESHOLD}, log2FC>={LFC_THRESHOLD})"),
    Line2D([0], [0], marker="o", color="w",
           markerfacecolor=color_map["Down"], markersize=7,
           label=f"Down (padj<{PADJ_THRESHOLD}, log2FC<=-{LFC_THRESHOLD})"),
    Line2D([0], [0], marker="o", color="w",
           markerfacecolor=color_map["NS"], markersize=7,
           label="NS"),
]
ax.legend(handles=legend_elems, loc="lower center",
          bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False, fontsize=9)

# Label top-N significant genes (by smallest padj among significant ones)
sig = df[df["status"] != "NS"].copy()
top = sig.nsmallest(TOP_N_LABEL, "padj")
for _, row in top.iterrows():
    ax.annotate(
        row["gene"],
        xy=(row["log2FoldChange"], row["neg_log10_padj"]),
        xytext=(3, 3), textcoords="offset points",
        fontsize=7, color="black",
    )

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()

# ---------------------------------------------------------------------------
# Save outputs
# ---------------------------------------------------------------------------
png_path = OUTPUT_DIR / "volcano.png"
pdf_path = OUTPUT_DIR / "volcano.pdf"
fig.savefig(png_path, dpi=300, bbox_inches="tight")
fig.savefig(pdf_path, bbox_inches="tight")
plt.close(fig)

# Also save the classified table for reference
df.drop(columns=["neg_log10_padj"]).to_csv(
    OUTPUT_DIR / "deg_classified.csv", index=False
)

print(f"Saved: {png_path}")
print(f"Saved: {pdf_path}")
print(f"Saved: {OUTPUT_DIR / 'deg_classified.csv'}")
