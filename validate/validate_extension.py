"""Independent validator for the sealed extension run (results/extension/).

Written from PROTOCOL.md and the raw outputs only. Imports nothing from src/ or scripts/.
Usage: validate_extension.py [run_dir] [output_json]
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy.stats import spearmanr, wilcoxon

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL_SEEDS = list(range(0, 60))
DEV_SEEDS = set(range(1000, 1020))
LENGTHS = (3, 10)
SIZE = 30
N_PAIRS = 30
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def clip(x):
    return min(1.0, max(-1.0, float(x)))


def recompute(rows):
    """Primary endpoint and counts from PROTOCOL.md, Primary endpoint and Analysis plan."""
    by = {(r["seed"], r["length"]): r for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    d = []
    for s in seeds:
        g3 = clip(by[(s, 3)]["regret"]) - clip(by[(s, 3)]["partial_return"])
        g10 = clip(by[(s, 10)]["regret"]) - clip(by[(s, 10)]["partial_return"])
        d.append(g3 - g10)
    d = np.array(d)
    nonzero = int(np.sum(np.abs(d) > 1e-6))
    p = float(wilcoxon(d, zero_method="wilcox").pvalue) if nonzero else 1.0
    boot = np.random.default_rng(0).choice(d, (10000, len(d))).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    if nonzero < 20:
        verdict = "inconclusive (discordant floor not met)"
    elif p < 0.05 and d.mean() > 0:
        verdict = "supported"
    elif p < 0.05 and d.mean() < 0:
        verdict = "refuted (gap grows with longer segments)"
    else:
        verdict = "inconclusive"
    drop = np.array([by[(s, 3)]["pr_tie_fraction"] - by[(s, 10)]["pr_tie_fraction"] for s in seeds])
    near = {str(L): {m: sum(1 for s in seeds if by[(s, L)][m] > 0.9) for m in ("regret", "partial_return")}
            for L in LENGTHS}
    return {"n_mdps": len(seeds), "mean_d": float(d.mean()), "ci95": [float(lo), float(hi)], "wilcoxon_p": p,
            "discordant": nonzero, "verdict": verdict,
            "mechanism_spearman_tie_drop_vs_d": float(spearmanr(drop, d).statistic),
            "mean_tie_fraction": {str(L): float(np.mean([by[(s, L)]["pr_tie_fraction"] for s in seeds])) for L in LENGTHS},
            "near_optimal_counts": near}


def close(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(map(str, a)) == set(map(str, b)) and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(float(a) - float(b)) <= TOL


def check_rows(rows, summary):
    """Every check returns (name, ok, detail). Rows are taken in file order."""
    out = []
    keys = [(r.get("seed"), r.get("length")) for r in rows]
    expected = [(s, L) for s in EVAL_SEEDS for L in LENGTHS]
    out.append(("row count", len(rows) == 120, f"{len(rows)} rows, expected 120 (60 MDPs x 2 lengths)"))
    out.append(("no duplicate (seed, length)", len(set(keys)) == len(keys), f"{len(set(keys))} unique of {len(keys)}"))
    out.append(("cohort is seeds 0 to 59", sorted({k[0] for k in keys}) == EVAL_SEEDS,
                f"{len({k[0] for k in keys})} distinct seeds"))
    leak = sorted({k[0] for k in keys} & DEV_SEEDS)
    out.append(("no development seed in evaluation", not leak, f"dev seeds present: {leak}"))
    out.append(("each seed has both lengths", set(keys) == set(expected), "lengths per seed are {3, 10}"))
    out.append(("runner write order (seed ascending, length 3 then 10)", keys == expected, "file order vs runner loop order"))
    out.append(("size is 30 preferences", all(r.get("size") == SIZE for r in rows), "size field on every row"))
    bad_tie = [k for r, k in zip(rows, keys)
               if not (0 <= r["pr_tie_fraction"] <= 1 and abs(r["pr_tie_fraction"] * N_PAIRS - round(r["pr_tie_fraction"] * N_PAIRS)) < 1e-9)]
    out.append(("tie fraction is k/30 in [0, 1]", not bad_tie, f"bad rows: {bad_tie[:5]}"))
    bad_val = [k for r, k in zip(rows, keys) for m in ("regret", "partial_return")
               if not (isinstance(r[m], (int, float)) and math.isfinite(r[m]) and r[m] <= 1 + 1e-6)]
    out.append(("normalized returns finite and at most 1", not bad_val, f"bad rows: {bad_val[:5]}"))
    if all(ok for _, ok, _ in out[:5]):
        rec = recompute(rows)
        out.append(("recomputed summary matches summary.json", close(rec, summary),
                    f"recomputed mean D {rec['mean_d']:.6f}, reported {summary.get('mean_d')}"))
    else:
        rec = None
        out.append(("recomputed summary matches summary.json", False, "skipped: identity checks failed"))
    return out, rec


def corruptions(rows):
    """Planted corruptions; each must be rejected by a content check (hashes not used)."""
    tests = []
    r = copy.deepcopy(rows)
    r[0], r[5] = r[5], r[0]
    tests.append(("reorder: swap rows 0 and 5 in the file", r))
    r = copy.deepcopy(rows)
    i = next(j for j, x in enumerate(r) if x["partial_return"] < 0.7)
    r[i]["partial_return"] += 0.25
    tests.append((f"score change: partial_return +0.25 on seed {r[i]['seed']} length {r[i]['length']}", r))
    r = copy.deepcopy(rows)
    r[-1]["seed"] = r[-2]["seed"] = 1000
    tests.append(("membership change: seed 59 replaced by dev seed 1000", r))
    r = copy.deepcopy(rows)
    r = [x for x in r if x["seed"] != 59] + [dict(x, seed=60) for x in r if x["seed"] == 59]
    tests.append(("membership change: seed 59 relabelled as seed 60", r))
    r = copy.deepcopy(rows)
    by = {(x["seed"], x["length"]): x for x in r}
    s = next(s for s in EVAL_SEEDS
             if abs((clip(by[(s, 3)]["regret"]) - clip(by[(s, 3)]["partial_return"]))
                    - (clip(by[(s, 10)]["regret"]) - clip(by[(s, 10)]["partial_return"]))) > 0.05)
    for L in LENGTHS:
        a = by[(s, L)]
        a["regret"], a["partial_return"] = a["partial_return"], a["regret"]
    tests.append((f"label flip: regret and partial_return swapped at both lengths of seed {s}", r))
    r = copy.deepcopy(rows)
    by = {(x["seed"], x["length"]): x for x in r}
    by[(s, 3)]["length"], by[(s, 10)]["length"] = 10, 3
    r = sorted(r, key=lambda x: (x["seed"], x["length"]))
    tests.append((f"label flip: length labels 3 and 10 swapped for seed {s}, file re-sorted", r))
    return tests


def main(run_dir=os.path.join(PKG, "results", "extension"),
         out_path=os.path.join(PKG, "results", "extension-validation.json")):
    raw_p, sum_p = os.path.join(run_dir, "raw.jsonl"), os.path.join(run_dir, "summary.json")
    rows = [json.loads(line) for line in open(raw_p)]
    summary = json.load(open(sum_p))
    checks, rec = check_rows(rows, summary)
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    changed = [f for f, h in freeze["files"].items() if sha256(os.path.join(PKG, f)) != h]
    checks.append(("sealed files unchanged (results/freeze.json)", not changed,
                   f"{len(freeze['files']) - len(changed)} of {len(freeze['files'])} hashes match"))
    prog = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl"))]
    pseeds = [p.get("seed") for p in prog]
    checks.append(("progress log covers seeds 0 to 59 once each", pseeds == EVAL_SEEDS, f"{len(pseeds)} progress lines"))
    ctests = []
    for name, bad in corruptions(rows):
        cks, _ = check_rows(bad, summary)
        failed = [n for n, ok, _ in cks if not ok]
        ctests.append({"name": name, "rejected": bool(failed), "caught_by": failed})
    passed = all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ctests)
    record = {"validator": "validate/validate_extension.py",
              "inputs": {os.path.relpath(p, PKG): sha256(p) for p in (raw_p, sum_p, os.path.join(PKG, "PROTOCOL.md"))},
              "passed": passed,
              "checks": [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks],
              "corruption_tests": ctests,
              "recomputed": {"primary_endpoint": rec["mean_d"] if rec else None, **(rec or {})}}
    with open(out_path, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [n for n, ok, _ in checks if not ok],
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "of": len(ctests)}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
