"""Clean rerun driver: calls the sealed runner and analysis, writing into results/rerun/."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze_extension  # noqa: E402
import run_extension  # noqa: E402

OUT = os.path.join(PKG, "results", "rerun")
os.makedirs(OUT, exist_ok=True)
run_extension.main(out_dir=OUT)
rows = [json.loads(line) for line in open(os.path.join(OUT, "raw.jsonl"))]
summary = analyze_extension.analyze(rows)
with open(os.path.join(OUT, "summary.json"), "x") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary))
