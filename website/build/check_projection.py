"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    if data.get("summary") != summary:
        problems.append("summary differs from results/extension/summary.json")
    raw = {}
    for line in open(os.path.join(PKG, "results", "extension", "raw.jsonl")):
        r = json.loads(line)
        raw[(r["seed"], str(r["length"]))] = r
    if len(data.get("mdps", [])) != summary["n_mdps"]:
        problems.append("mdp row count differs from n_mdps")
    for row in data.get("mdps", []):
        gaps = {}
        for L, v in row["lengths"].items():
            r = raw[(row["seed"], L)]
            for k in ("regret", "partial_return"):
                if abs(v[k] - max(-1.0, min(1.0, r[k]))) > 1e-6:
                    problems.append(f"seed {row['seed']} length {L} {k} differs")
            if v["ties"] != round(r["pr_tie_fraction"] * 30):
                problems.append(f"seed {row['seed']} length {L} ties differ")
            gaps[L] = v["regret"] - v["partial_return"]
        if abs(row["d"] - (gaps["3"] - gaps["10"])) > 1e-5:
            problems.append(f"seed {row['seed']} d differs")
    mean_d = sum(r["d"] for r in data.get("mdps", [])) / max(1, len(data.get("mdps", [])))
    if abs(mean_d - summary["mean_d"]) > 1e-5:
        problems.append(f"mean of projected d {mean_d} differs from summary {summary['mean_d']}")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
