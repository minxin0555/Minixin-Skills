"""Generate three realistic mock biology tables for bio-figure evaluation.

Outputs:
  - deg.csv        : differential expression result table (~3000 genes)
  - survival.csv   : Kaplan-Meier ready time/event/group table (~200 patients)
  - expr.csv       : long-form expression table (50 samples x 2 groups x 5 genes)
"""

import numpy as np
import pandas as pd
from pathlib import Path

OUT = Path(__file__).resolve().parent
rng = np.random.default_rng(7)

# ----- 1. DEG table -----
n_genes = 3000
gene_ids = [f"GENE{i+1:05d}" for i in range(n_genes)]
log2fc = rng.normal(0, 0.6, n_genes)
# inject ~250 real signals
sig_idx = rng.choice(n_genes, size=250, replace=False)
log2fc[sig_idx] += rng.choice([-1, 1], size=250) * rng.uniform(1.5, 4.0, 250)
# pvalues: signal genes get small p, others uniform-ish around 0.5
pvalue = np.full(n_genes, np.nan)
pvalue[:] = rng.uniform(0, 1, n_genes)
pvalue[sig_idx] = 10 ** rng.uniform(-12, -3, 250)
# adjust with BH-ish floor
order = np.argsort(pvalue)
ranks = np.empty_like(order)
ranks[order] = np.arange(1, n_genes + 1)
padj = pvalue * n_genes / ranks
padj = np.clip(padj, 0, 1)

deg = pd.DataFrame({
    "gene": gene_ids,
    "log2FoldChange": log2fc,
    "pvalue": pvalue,
    "padj": padj,
})
deg.to_csv(OUT / "deg.csv", index=False)
print(f"wrote deg.csv  shape={deg.shape}")

# ----- 2. Survival table -----
n_pat = 200
group = rng.choice(["high_MYC", "low_MYC"], size=n_pat, p=[0.45, 0.55])
# baseline hazards differ by group
lam = np.where(group == "high_MYC", 1/14.0, 1/30.0)  # exponential hazards => median 14 vs 30 months
time_event = rng.exponential(1/lam)
time_cens = rng.exponential(60, n_pat)
time = np.minimum(time_event, time_cens)
event = (time_event <= time_cens).astype(int)

survival = pd.DataFrame({
    "patient_id": [f"P{i+1:04d}" for i in range(n_pat)],
    "time": np.round(time, 2),
    "event": event,
    "group": group,
})
survival.to_csv(OUT / "survival.csv", index=False)
print(f"wrote survival.csv  shape={survival.shape}  events={event.sum()}/{n_pat}")

# ----- 3. Expression table (long form, for mode-A recommendation) -----
genes = ["BRCA1", "TP53", "MYC", "EGFR", "CDKN2A"]
samples_per_group = 30
rows = []
for g in ["tumour", "normal"]:
    base = {"BRCA1": 7.0, "TP53": 9.5, "MYC": 6.0, "EGFR": 8.0, "CDKN2A": 5.5}
    shift = {"BRCA1": -1.2, "TP53": -0.4, "MYC": +1.5, "EGFR": +0.6, "CDKN2A": -1.8}
    for s in range(samples_per_group):
        for gn in genes:
            mu = base[gn] + (shift[gn] if g == "tumour" else 0.0)
            val = rng.normal(mu, 0.6)
            rows.append({"sample": f"{g}_{s+1:02d}", "group": g, "gene": gn, "expression": val})

expr = pd.DataFrame(rows)
expr.to_csv(OUT / "expr.csv", index=False)
print(f"wrote expr.csv  shape={expr.shape}")
