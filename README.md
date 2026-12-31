# Segment length and the regret preference model

[Study website](https://harsh23kashyap.github.io/preference-model-segment-length/)

A small study of one result in Knox et al., "Models of human preference for learning reward functions" (arXiv 2206.02231v3, https://arxiv.org/abs/2206.02231v3). The paper shows that a reward learner that assumes people judge segments by regret beats one that assumes they judge by partial return (the sum of rewards), on synthetic gridworlds with segments of 3 actions (Section 6.2, Figure 10). This project rebuilds the comparison in numpy and asks whether the advantage shrinks when segments grow to 10 actions.

## Question
Does the regret model's advantage over the partial return model shrink when segments grow from 3 to 10 actions?

## Finding
Inconclusive. On 60 synthetic gridworlds (seeds 0 to 59) at 30 noiseless preferences, the mean change in the advantage (D) was 0.057, with a bootstrap 95% interval of -0.083 to 0.211 and a Wilcoxon p of 0.914. 40 of 60 MDPs had a nonzero D. The sealed target (p below 0.05 with mean D above 0) was missed. This design could detect a mean change of 0.34 or larger, so a smaller effect is not ruled out, and equivalence is not shown (the interval is wider than plus or minus 0.15).

Control: the partial return learner ran on the same MDPs and segment pairs and was fitted the same way. Near optimal counts, regret vs partial return: 53 vs 49 of 60 at length 3, 54 vs 49 of 60 at length 10.

## What was reproduced, extended and measured
- Reproduced (baseline, 20 development MDPs, seeds 1000 to 1019, length 3): near optimal regret vs partial return 10 vs 5, 18 vs 12 and 20 vs 19 of 20 at 3, 30 and 300 preferences. The paper reports 51 vs 41, 83 vs 73 and 97 vs 86 of 100. The ordering held within a tolerance written before the run (BASELINE_FIDELITY.md).
- Extended: segment length 3 against 10, under a protocol sealed before the evaluation run (PROTOCOL.md, results/freeze.json).
- Measured: D, its interval and test, near optimal counts, and the partial return tie fraction (0.239 at length 3, 0.088 at length 10; Spearman 0.223 with D, not tested).
- The site (website/) lets a reader pick a gridworld, compare the two learners, and export the shown data with its provenance.

## Install and run
Needs uv (0.11 or later), Python 3, and Node with npm for the site.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python -B validate/validate_extension.py results/extension "$(mktemp -d)/validation.json"
```

Fresh rerun of the evaluation into a new folder (about 75 seconds on a laptop CPU):

```
environment/.venv/bin/python -B -c "import sys; sys.path.insert(0, 'scripts'); import run_extension; run_extension.main(out_dir=sys.argv[1])" "$(mktemp -d)"
```

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

## Evidence labels
- Primary result, control counts and mechanism numbers: actual local execution.
- Validator (validate/validate_extension.py, imports nothing from src/ or scripts/): separately implemented local validation, 12 of 12 checks passed, 6 of 6 planted corruptions rejected.
- Rerun: clean rerun, 120 of 120 rows matched with a maximum absolute difference of 0.0.
- Minimum detectable effect: locally frozen.
- Site: locally QA checked (40 of 40 checks). Hosting: awaiting deployment.

## Limits
- A reimplementation, not the authors' code. Deviations: discount 0.99, 5 features instead of 6, a log-sum-exp regret learner over 50 input policies, ties labelled 0.5, reward signs taken from the code, the -100 failure value left out.
- Synthetic deterministic gridworlds and noiseless labels only. Nothing here bears on human preferences or stochastic MDPs.
- 60 MDPs and 2 segment lengths. Quick depth, with no literature search.

## Licenses and credits
Our code and text: MIT (LICENSE). Data and third-party terms: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The paper is cited, not redistributed. The authors' repository has no license, so none of its code is used here.

Written by Harsh Kashyap with help from AI tools. Not affiliated with or endorsed by the paper's authors or their institutions.
