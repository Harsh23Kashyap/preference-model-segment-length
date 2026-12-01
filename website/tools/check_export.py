"""Accept an exported gridworld record only if it matches the bundled data.json exactly. Run from the package folder."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def bundled_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("FAIL no bundled data.json")


def main(path):
    exp = json.load(open(path))
    data = bundled_data()
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if digest != data["data_sha256"]:
        problems.append("bundled data.json does not match its own sha256")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or not in claims")
    rows = {r["seed"]: r for r in data["mdps"]}
    cases = exp.get("cases") or []
    if len(cases) != 2:
        problems.append("expected 2 cases")
    for case in cases:
        if rows.get(case.get("seed")) != case:
            problems.append(f"case {case.get('seed')} differs from the bundled row")
    s = data["summary"]
    if exp.get("primary") != {"mean_d": s["mean_d"], "ci95": s["ci95"], "n_mdps": s["n_mdps"]}:
        problems.append("primary endpoint differs from the bundled summary")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
