"""Sealed extension run: segment length 3 vs 10 at 30 noiseless preferences on evaluation seeds 0 to 59."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
import prefs  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_SEEDS = range(0, 60)
SIZE = 30
LENGTHS = (3, 10)


def main(out_dir=os.path.join(PKG, "results", "extension")):
    changed = integrity.check_seal(PKG)
    if changed:
        sys.exit(f"seal check failed, refusing to run: {changed}")
    raw = integrity.open_new(os.path.join(out_dir, "raw.jsonl"))
    progress = os.path.join(out_dir, "progress.jsonl")
    with raw:
        for seed in EVAL_SEEDS:
            for length in LENGTHS:
                for row in prefs.run_mdp(seed, [SIZE], length):
                    raw.write(json.dumps(row) + "\n")
                    raw.flush()
            integrity.append_progress(progress, {"seed": seed, "done": True})
    print("wrote", os.path.join(out_dir, "raw.jsonl"))


if __name__ == "__main__":
    main()
