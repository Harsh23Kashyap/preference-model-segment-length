"""Development-slice runs before the seal: baseline ordering at length 3 and the length-10 power check."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import prefs  # noqa: E402

PKG = os.path.dirname(HERE)
DEV_SEEDS = range(1000, 1020)


def main(name, sizes, lengths):
    out = os.path.join(PKG, "results", "dev", f"{name}.jsonl")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "x") as f:
        for seed in DEV_SEEDS:
            for length in lengths:
                for row in prefs.run_mdp(seed, sizes, length):
                    f.write(json.dumps(row) + "\n")
                    f.flush()
    print("wrote", out)


if __name__ == "__main__":
    if sys.argv[1] == "baseline":
        main("baseline", [3, 30, 300], [3])
    elif sys.argv[1] == "power":
        main("power", [300], [10])
    elif sys.argv[1] == "power30":
        main("power30", [30], [10])
