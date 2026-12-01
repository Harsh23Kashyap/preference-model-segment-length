"""Primary endpoint, mechanism check and secondary measures for the sealed extension run."""
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr, wilcoxon

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402


def gap(row):
    return float(np.clip(row["regret"], -1, 1) - np.clip(row["partial_return"], -1, 1))


def analyze(rows, n_boot=10000, seed=0):
    by = {(r["seed"], r["length"]): r for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    d = np.array([gap(by[(s, 3)]) - gap(by[(s, 10)]) for s in seeds])
    tie_drop = np.array([by[(s, 3)]["pr_tie_fraction"] - by[(s, 10)]["pr_tie_fraction"] for s in seeds])
    rng = np.random.default_rng(seed)
    boot = rng.choice(d, (n_boot, len(d))).mean(axis=1)
    discordant = int(np.sum(np.abs(d) > 1e-6))
    p = float(wilcoxon(d, zero_method="wilcox").pvalue) if discordant else 1.0
    lo, hi = np.percentile(boot, [2.5, 97.5])
    if discordant < 20:
        verdict = "inconclusive (discordant floor not met)"
    elif p < 0.05 and d.mean() > 0:
        verdict = "supported"
    elif p < 0.05 and d.mean() < 0:
        verdict = "refuted (gap grows with longer segments)"
    else:
        verdict = "inconclusive"
    rho = spearmanr(tie_drop, d).statistic if np.std(tie_drop) > 0 and np.std(d) > 0 else float("nan")
    near = {L: {m: int(sum(by[(s, L)][m] > 0.9 for s in seeds)) for m in ("regret", "partial_return")} for L in (3, 10)}
    return {"n_mdps": len(seeds), "mean_d": float(d.mean()), "ci95": [float(lo), float(hi)], "wilcoxon_p": p,
            "discordant": discordant, "verdict": verdict, "mechanism_spearman_tie_drop_vs_d": float(rho),
            "mean_tie_fraction": {L: float(np.mean([by[(s, L)]["pr_tie_fraction"] for s in seeds])) for L in (3, 10)},
            "near_optimal_counts": near}


def main():
    raw = os.path.join(PKG, "results", "extension", "raw.jsonl")
    rows = [json.loads(line) for line in open(raw)]
    summary = analyze(rows)
    with integrity.open_new(os.path.join(PKG, "results", "extension", "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
