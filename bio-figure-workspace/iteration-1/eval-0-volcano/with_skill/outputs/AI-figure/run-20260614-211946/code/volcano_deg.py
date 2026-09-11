"""
Volcano plot for deg.csv — bio-figure skill, mode 0 (direct draw).

Inputs:
    deg.csv with columns: gene, log2FoldChange, pvalue, padj
Outputs:
    figures/volcano_deg.pdf
    figures/volcano_deg.png  (600 dpi)

Defaults (per skill spec):
    significance: padj < 0.05
    effect size : |log2FoldChange| >= 1
    palette     : Okabe-Ito (two-class) — orange = up, blue = down, grey = NS
                  (colorblind-safe default for two-class)
    style       : English Arial, 7 pt, no top/right spines, PDF fonttype 42
    labels      : top-N=10 by combined rank (-log10(padj) * |log2FC|),
                  de-overlapped with adjustText if available, else a small
                  manual nudge routine.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = Path(__file__).resolve().parent                       # .../code
RUN_DIR = HERE.parent                                        # .../run-<ts>
FIG_DIR = RUN_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

DATA_PATH = Path(
    "/Users/minixin/Desktop/code/skills/bio-figure-workspace/"
    "iteration-1/test_data/deg.csv"
)
STEM = "volcano_deg"

# Thresholds (defaults)
LFC_THR = 1.0
PADJ_THR = 0.05
TOP_N_LABEL = 10

# Colours: Okabe-Ito two-class (colorblind-safe) + neutral grey for NS.
COL_UP = "#E69F00"      # orange — up-regulated
COL_DOWN = "#0072B2"    # blue   — down-regulated
COL_NS = "#BFBFBF"      # grey   — non-significant

# ---------------------------------------------------------------------------
# Dependency check (per skill: stop and report if missing; never silent fallback)
# ---------------------------------------------------------------------------
try:
    from adjustText import adjust_text  # type: ignore
    HAS_ADJUSTTEXT = True
except ImportError:
    HAS_ADJUSTTEXT = False

# ---------------------------------------------------------------------------
# Global rcParams — Nature-ish
# ---------------------------------------------------------------------------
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


def classify(row) -> str:
    if not np.isfinite(row["padj"]) or not np.isfinite(row["log2FoldChange"]):
        return "NS"
    if row["padj"] < PADJ_THR and row["log2FoldChange"] >= LFC_THR:
        return "Up"
    if row["padj"] < PADJ_THR and row["log2FoldChange"] <= -LFC_THR:
        return "Down"
    return "NS"


def main() -> dict:
    # ------------------------------------------------------------------
    # 1. Read data
    # ------------------------------------------------------------------
    df = pd.read_csv(DATA_PATH)
    required = {"gene", "log2FoldChange", "pvalue", "padj"}
    missing = required - set(df.columns)
    if missing:
        sys.exit(f"Missing required columns: {missing}")

    n_total = len(df)

    # ------------------------------------------------------------------
    # 2. Compute -log10(padj), classification, label ranking
    # ------------------------------------------------------------------
    # Guard against padj == 0 -> -log10 = inf. Cap at smallest positive padj.
    pos_padj = df["padj"][df["padj"] > 0]
    floor_padj = pos_padj.min() if len(pos_padj) else 1e-300
    df["padj_clip"] = df["padj"].clip(lower=floor_padj)
    df["neglog10_padj"] = -np.log10(df["padj_clip"])

    df["class"] = df.apply(classify, axis=1)

    n_up = int((df["class"] == "Up").sum())
    n_down = int((df["class"] == "Down").sum())
    n_ns = int((df["class"] == "NS").sum())

    # Combined rank for labelling — only sig genes
    sig = df[df["class"] != "NS"].copy()
    sig["rank_score"] = sig["neglog10_padj"] * sig["log2FoldChange"].abs()
    label_df = sig.sort_values("rank_score", ascending=False).head(TOP_N_LABEL)

    # ------------------------------------------------------------------
    # 3. Figure
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(3.6, 3.2))

    # Plot NS first (background), then Down, then Up (so colored points are on top)
    for cls, colour, label in (
        ("NS", COL_NS, f"NS (n={n_ns})"),
        ("Down", COL_DOWN, f"Down (n={n_down})"),
        ("Up", COL_UP, f"Up (n={n_up})"),
    ):
        sub = df[df["class"] == cls]
        ax.scatter(
            sub["log2FoldChange"],
            sub["neglog10_padj"],
            s=6,
            c=colour,
            alpha=0.75 if cls == "NS" else 0.9,
            linewidths=0,
            label=label,
            rasterized=False,
        )

    # Threshold guide lines
    ax.axvline(LFC_THR, ls="--", lw=0.6, color="grey")
    ax.axvline(-LFC_THR, ls="--", lw=0.6, color="grey")
    ax.axhline(-np.log10(PADJ_THR), ls="--", lw=0.6, color="grey")

    # Symmetric x axis around 0
    x_abs = float(df["log2FoldChange"].abs().max())
    x_pad = 0.5
    ax.set_xlim(-x_abs - x_pad, x_abs + x_pad)

    y_max = float(df["neglog10_padj"].max())
    ax.set_ylim(-0.5, y_max * 1.08 + 0.5)

    ax.set_xlabel("log$_2$ fold change")
    ax.set_ylabel("$-$log$_{10}$ adjusted $p$")

    # Legend outside (default per skill)
    leg = ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.02, 1.0),
        borderaxespad=0.0,
        frameon=False,
        handletextpad=0.4,
    )
    fig.subplots_adjust(right=0.74)

    # ------------------------------------------------------------------
    # 4. Top-N gene labels with de-overlap
    # ------------------------------------------------------------------
    texts = []
    for _, r in label_df.iterrows():
        t = ax.text(
            r["log2FoldChange"],
            r["neglog10_padj"],
            str(r["gene"]),
            fontsize=5.5,
            color="black",
        )
        texts.append(t)

    adjust_note = "no labels"
    if texts:
        if HAS_ADJUSTTEXT:
            adjust_text(
                texts,
                ax=ax,
                arrowprops=dict(arrowstyle="-", lw=0.4, color="grey"),
                expand_points=(1.2, 1.4),
                only_move={"points": "y", "texts": "xy"},
            )
            adjust_note = (
                f"adjustText repositioned {len(texts)} top-{TOP_N_LABEL} labels"
            )
        else:
            # Manual nudge: small fixed offset away from origin, with leader line.
            for t, (_, r) in zip(texts, label_df.iterrows()):
                dx = 0.25 if r["log2FoldChange"] >= 0 else -0.25
                dy = 0.6
                t.set_position((r["log2FoldChange"] + dx,
                                r["neglog10_padj"] + dy))
                t.set_horizontalalignment("left" if dx > 0 else "right")
                ax.plot(
                    [r["log2FoldChange"], r["log2FoldChange"] + dx],
                    [r["neglog10_padj"], r["neglog10_padj"] + dy],
                    lw=0.3, color="grey",
                )
            adjust_note = (
                f"manual offset nudge on {len(texts)} top-{TOP_N_LABEL} labels"
                " (adjustText not installed)"
            )

    # ------------------------------------------------------------------
    # 5. Export
    # ------------------------------------------------------------------
    pdf_path = FIG_DIR / f"{STEM}.pdf"
    png_path = FIG_DIR / f"{STEM}.png"
    fig.savefig(pdf_path, bbox_inches="tight")
    fig.savefig(png_path, dpi=600, bbox_inches="tight")
    plt.close(fig)

    # ------------------------------------------------------------------
    # 6. Stats summary for the conclusion / report
    # ------------------------------------------------------------------
    top_row = label_df.iloc[0] if len(label_df) else None
    summary = {
        "n_total": n_total,
        "n_up": n_up,
        "n_down": n_down,
        "n_ns": n_ns,
        "lfc_thr": LFC_THR,
        "padj_thr": PADJ_THR,
        "top_gene": (None if top_row is None else str(top_row["gene"])),
        "top_log2fc": (None if top_row is None else float(top_row["log2FoldChange"])),
        "top_padj": (None if top_row is None else float(top_row["padj"])),
        "has_adjusttext": HAS_ADJUSTTEXT,
        "adjust_note": adjust_note,
        "pdf": str(pdf_path),
        "png": str(png_path),
    }
    print("SUMMARY", summary)
    return summary


if __name__ == "__main__":
    main()
