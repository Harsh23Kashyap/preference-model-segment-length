# Substance: study-039

## What an expert learns
In a numpy reimplementation on 60 synthetic gridworlds, going from 3-action to 10-action segments cut partial return ties from 0.239 to 0.088, yet the regret model's lead in normalized return changed by only 0.057 (95% interval -0.083 to 0.211), so this test cannot say that the paper's length-3 result depends on segment length.

## Strongest objection
The design could only detect a mean change of 0.34 or more, and it used a reimplementation with its own deviations (discount 0.99, 5 features, a log-sum-exp regret learner, ties labelled 0.5). So the inconclusive result may reflect low power or a setup difference rather than the absence of a length effect in the authors' setting.

## Auditor verdict
Accept. The question is specific, the null result is framed as inconclusive with its power limit (detectable change 0.34) stated, and all 10 of 10 claims trace to recorded outputs. Not parked as thin: the reproduction, the sealed extension, an independent validator and a clean rerun all exist on disk.
