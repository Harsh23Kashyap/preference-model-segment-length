"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def clip(x):
    return max(-1.0, min(1.0, x))


def mdp_rows():
    """One row per evaluation gridworld: clipped normalized returns, tie counts out of 30 and D, as in PROTOCOL.md."""
    by_seed = {}
    for line in open(os.path.join(PKG, "results", "extension", "raw.jsonl")):
        r = json.loads(line)
        by_seed.setdefault(r["seed"], {})[str(r["length"])] = {
            "regret": round(clip(r["regret"]), 6),
            "partial_return": round(clip(r["partial_return"]), 6),
            "ties": round(r["pr_tie_fraction"] * 30),
        }
    rows = []
    for seed in sorted(by_seed):
        lens = by_seed[seed]
        gap = {L: lens[L]["regret"] - lens[L]["partial_return"] for L in ("3", "10")}
        rows.append({"seed": seed, "lengths": lens, "d": round(gap["3"] - gap["10"], 6)})
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims]}
    data["summary"] = json.load(open(os.path.join(PKG, "results", "extension", "summary.json")))
    data["mdps"] = mdp_rows()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
