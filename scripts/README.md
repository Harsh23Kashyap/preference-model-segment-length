# scripts

- run_extension.py: the sealed evaluation run (seeds 0 to 59, segment lengths 3 and 10, 30 noiseless preferences). Refuses to run if a sealed file changed. Writes raw.jsonl and progress.jsonl.
- analyze_extension.py: computes D, the bootstrap interval, the Wilcoxon test, near optimal counts and tie fractions from raw.jsonl into summary.json.
- dev_slice.py: the development slice (seeds 1000 to 1019) used for the baseline and the power estimate.
- rerun_clean.py: the clean rerun driver used once into ../results/rerun/. It refuses to overwrite an existing summary, so a fresh rerun should call run_extension.main with a new output folder (see ../README.md).
