# Findings: study-039

Paper: Knox et al., "Models of human preference for learning reward functions" (arXiv 2206.02231v3), Section 6.2, Figure 10. Everything below comes from a fresh numpy reimplementation (src/prefs.py) on synthetic deterministic gridworlds, not from the authors' code. Evidence label for the run: actual local execution, checked by a separately implemented local validation and a clean rerun.

## Primary result
Question: does the advantage of the regret preference model over the partial return model shrink when segments grow from 3 actions to 10 actions?

Result: inconclusive. On 60 evaluation MDPs (seeds 0 to 59) at 30 noiseless preferences, the mean of D (the regret minus partial return gap in normalized return at length 3, minus the same gap at length 10) was 0.057. The bootstrap 95% interval was -0.083 to 0.211, and the two-sided Wilcoxon signed-rank p was 0.914. 40 of 60 MDPs had a nonzero D, above the floor of 20. The sealed target was p below 0.05 with mean D above 0, and the run missed it. The minimum detectable mean D at 60 MDPs was 0.34, so an effect smaller than that could still exist.

## Control
The partial return learner ran on the same MDPs and the same segment pairs and was fitted the same way. Near optimal counts (normalized return above 0.9), regret vs partial return, out of 60 MDPs:
- length 3: 53 vs 49
- length 10: 54 vs 49

Regret led partial return by 4 of 60 at length 3 and by 5 of 60 at length 10. Its lead did not shrink in these counts.

## Mechanism check
The mean partial return tie fraction fell from 0.239 at length 3 to 0.088 at length 10. The Spearman correlation between each MDP's drop in tie fraction and its D was 0.223. That sign matches the hypothesis. No test was run on it, by design, so it is a number and not support.

## Baseline
On a 20-MDP development slice (seeds 1000 to 1019, length 3, noiseless), regret vs partial return near optimal counts were 10 vs 5 of 20 at 3 preferences, 18 vs 12 of 20 at 30, and 20 vs 19 of 20 at 300. The paper reports 51 vs 41, 83 vs 73 and 97 vs 86 of 100. The reported ordering held within the tolerance set before the run.

## What failed
- The hypothesis that longer segments shrink the regret advantage was not supported. The data also do not refute it.
- The plan moved the endpoint from 300 to 30 preferences before the seal. At 300 only 5 of 20 development MDPs had a nonzero paired difference, which is a ceiling.
- Equivalence was not shown: the interval of -0.083 to 0.211 is wider than the margin of plus or minus 0.15.

## Checks
- The validator (validate/validate_extension.py) imports nothing from src/ or scripts/. It passed 12 of 12 checks and rejected 6 of 6 planted corruptions.
- The clean rerun compared 120 of 120 rows with a maximum absolute difference of 0.0 and gave the same verdict.

## Limits
- This is a reimplementation with listed deviations from the paper: discount 0.99, 5 features instead of 6, a log-sum-exp regret learner over 50 input policies, ties labelled 0.5, reward signs taken from the code, and the -100 failure value left out (BASELINE_FIDELITY.md, Ours).
- Only synthetic deterministic gridworlds and noiseless labels were tested. Nothing here bears on human preferences, stochastic MDPs or the authors' exact learner.
- 60 MDPs and 2 segment lengths. Quick depth, with no literature search.

## Unrun
- Stochastic-generator conditions and the full 100-MDP, 7-size baseline (PROTOCOL.md, Unrun).
- Any length other than 3 and 10, and any preference set size other than 30 for the primary endpoint.
- The human-preference half of the paper. Its Dataverse data license was not checked.
