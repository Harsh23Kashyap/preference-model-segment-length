# Claims: study-039

Every sentence and number that may appear on the site or in the email. Machine copy: claims.json.

## C1
On 60 synthetic gridworlds, the regret model's advantage over the partial return model did not detectably shrink when segments grew from 3 to 10 actions: mean change 0.057, 95% interval -0.083 to 0.211, Wilcoxon p 0.914, so the result is inconclusive.
- Label: actual local execution
- Evidence: results/extension/summary.json#/mean_d, results/extension/summary.json#/ci95, results/extension/summary.json#/wilcoxon_p, results/extension/summary.json#/verdict, results/extension/summary.json#/n_mdps
- Display values: 60, 3, 10, 0.057, 95%, -0.083, 0.211, 0.914

## C2
40 of 60 MDPs had a nonzero paired difference, above the sealed floor of 20.
- Label: actual local execution
- Evidence: results/extension/summary.json#/discordant, PROTOCOL.md
- Display values: 40, 60, 20

## C3
The smallest mean change this design could detect was 0.34, so a smaller effect is not ruled out.
- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 0.34

## C4
Near optimal counts, regret vs partial return, were 53 vs 49 of 60 at length 3 and 54 vs 49 of 60 at length 10.
- Label: actual local execution
- Evidence: results/extension/summary.json#/near_optimal_counts
- Display values: 53, 49, 60, 3, 54, 10

## C5
The partial return tie fraction fell from 0.239 at length 3 to 0.088 at length 10, and its per-MDP drop correlated with the change at Spearman 0.223, with no test run.
- Label: actual local execution
- Evidence: results/extension/summary.json#/mean_tie_fraction, results/extension/summary.json#/mechanism_spearman_tie_drop_vs_d
- Display values: 0.239, 3, 0.088, 10, 0.223

## C6
On a 20-MDP development slice at length 3, the reimplementation reproduced the paper's ordering: 10 vs 5, 18 vs 12 and 20 vs 19 of 20 near optimal at 3, 30 and 300 preferences, against reported 51 vs 41, 83 vs 73 and 97 vs 86 of 100.
- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/dev/baseline.jsonl
- Display values: 20, 3, 10, 5, 18, 12, 19, 30, 300, 51, 41, 83, 73, 97, 86, 100

## C7
An independent validator passed 12 of 12 checks and rejected 6 of 6 planted corruptions.
- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 12, 6

## C8
A clean rerun matched 120 of 120 rows with a maximum absolute difference of 0.0 and the same verdict.
- Label: clean rerun
- Evidence: results/rerun.json#/rows_compared, results/rerun.json#/max_abs_difference, results/rerun.json#/matched
- Display values: 120, 0.0

## C9
Equivalence is not claimed, because the interval is wider than the margin of plus or minus 0.15.
- Label: actual local execution
- Evidence: results/extension/summary.json#/ci95, PROTOCOL.md
- Display values: 0.15

## C10
Stochastic gridworlds, the full 100-MDP baseline, other segment lengths and the human-preference data were not run.
- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 100

