# Baseline fidelity: study-039

Written on 2026-12-01 before the baseline ran. Verdict appended after the run.

## Reported
- Paper: arXiv 2206.02231v3, Section 6.2, Figure 10 and Appendix F.2.1 Table 5 (noiseless condition, segment length 3, 100 random MDPs).
- Near-optimal MDPs (normalized return above 0.9), regret vs partial return, derived from Table 5: 51 vs 41 of 100 at 3 preferences, 83 vs 73 of 100 at 30, 97 vs 86 of 100 at 300.
- Reported ordering: regret at or above partial return at every preference set size.
- The authors release code (unlicensed, private use only) but no per-MDP outputs or logs that were checked in this stage, so this is a small rerun of the ordering, not a replay of released outputs.

## Ours
- Fresh numpy reimplementation in src/prefs.py, not the authors' code. Evidence label for the run: actual local execution.
- Development slice only: 20 MDPs, seeds 1000 to 1019. Sizes 3, 30 and 300. Segment length 3. Noiseless generators.
- Setting differences, each a deviation from the paper:
  - Discount 0.99 instead of undiscounted, so values stay finite for policies that never terminate.
  - 5 features (one-hot type of the cell entered: road, mildly good, mildly bad, terminal failure, terminal success) instead of the paper's 6. Mildly good cells do not disappear after a visit.
  - Reward signs follow generate_random_mdp.py lines 377 and 378 (success from {0, 1, 5, 10, 50}, failure from {-5, -10, -50}); the -100 failure value in the code, which the paper does not list, is left out.
  - Regret learning uses a log-sum-exp smooth max (temperature 0.5) over successor features of 50 input policies (optimal for rewards drawn uniformly from [-1, 1]^5), fitted with L-BFGS-B from zero weights with each weight bounded to [-50, 50]. The paper uses a softmax-weighted mean with temperature 0.001 and keeps the lowest-loss weights across epochs.
  - Noiseless ties are labelled 0.5.
  - Preference sets at each size are prefixes of one pool of 300 pairs per MDP.
  - Normalized return is (V_pi minus V_uniform) divided by (V_star minus V_uniform), averaged over non-terminal start states.

## Tolerance
Stated before the run. The baseline counts as reproducing the reported ordering if all three hold on the 20-MDP slice:
1. At size 300, regret near-optimal count is at least the partial return count.
2. Summed over sizes 3, 30 and 300, regret near-optimal count is at least the partial return count.
3. At size 300, the regret near-optimal rate is within 25 percentage points of the reported 97%, so at least 15 of 20.
A single size where partial return leads by 1 or 2 of 20 MDPs is inside the noise at this slice size and does not fail the check by itself. Exact counts are not expected to match.

## Verdict
Run on 2026-12-01, actual local execution, 22.5 s wall time. Output results/dev/baseline.jsonl, receipt results/dev/receipt-baseline.json.gz, log results/dev/dev-baseline.log.

| Size | Regret near optimal | Partial return near optimal | Reported (of 100) |
|---|---|---|---|
| 3 | 10 of 20 | 5 of 20 | 51 vs 41 |
| 30 | 18 of 20 | 12 of 20 | 83 vs 73 |
| 300 | 20 of 20 | 19 of 20 | 97 vs 86 |

Criterion 1 holds (20 vs 19 of 20 at 300). Criterion 2 holds (48 vs 36 of 60 summed). Criterion 3 holds (20 of 20 at 300, reported 97%). Within tolerance: the reimplementation shows the reported ordering on the development slice. At size 3 both rates sit below the paper's (50% and 25% of 20, against 51% and 41% of 100); with 20 MDPs and the deviations above this gap is not interpreted further.
