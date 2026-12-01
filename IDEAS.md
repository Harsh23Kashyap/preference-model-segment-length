# Ideas: study-039

## Candidates
1. Segment length: rerun the noiseless comparison at length 10 as well as 3, paired by MDP, and test whether the regret advantage shrinks as partial return ties become rarer. Cheap (about 2 minutes of CPU for 60 MDPs).
2. Tie-free control at length 3: drop pairs whose partial returns tie and compare the two models on the remaining pairs. Tests the same mechanism without changing length, but changes the pair distribution between models.
3. Stochastic transitions: add slip probability to the gridworld. The regret model's telescoping form no longer holds exactly, so the approximation error of the successor-feature regret learner could be measured against exact regret. Larger build, not doable in this time box.

## Novelty check
Not searched (quick depth). The closest paper met in the reading is the source paper itself, arXiv 2206.02231v3 (Section 2 notes the models coincide for segments that share a start and end in terminal states); the follow-up arXiv 2310.02456 was seen by title and author list only. Whether later work varies segment length for this comparison is unknown.

## Chosen hypothesis
Candidate 1. Mechanism: at length 3, about a quarter of random segment pairs tie on partial return, and such a pair gives the partial return learner a 0.5 label with no ordering information, while the regret learner still gets a strict label. At length 10 ties drop (24% to 10% on the development slice). Prediction: the per-MDP regret minus partial return normalized-return gap at 30 noiseless preferences is larger at length 3 than at length 10 (mean paired difference above 0). Outcomes that can be told apart: difference above 0 (supported), below 0 (refuted, the gap grows), or neither (inconclusive). Mechanism check: the per-MDP drop in tie fraction correlates positively with the per-MDP drop in gap.
