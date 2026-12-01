# Feasibility: study-039

## Tools
- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv for the environment (requires-python >= 3.12).
- numpy 2.5.5, scipy 1.18.1, pytest 9.2.0, pinned in environment/pyproject.toml and locked in environment/uv.lock (sha256 bc8fbcde2146f120870a151c0da0cc78c2641f4d227e449d133b4222b79c53b8).

## Install commands used
- `cd environment && uv lock && uv sync`

## Pinned inputs
- Paper: arXiv 2206.02231v3, PDF sha256 c8bb6c6a0706658ad3010c360e0c2394b998bca1dee83f0717e1b0168adc76d3 (cache/arxiv-2206.02231/).
- No data files: every MDP is generated from its integer seed by src/prefs.py.
- The authors' repository (commit 2de458b, no license) is not a dependency and no code from it is copied.

## Preflight
- tests/test_prefs.py: 7 of 7 passed on 2026-12-01.
- Smoke run on seed 999: 2.6 s CPU for two sizes on one MDP.
- Development slice timings (actual local execution, receipts in results/dev/): baseline 20 MDPs x 3 sizes in 22.5 s; length 10 at size 300 in 18.7 s; length 10 at size 30 in 19.7 s.
- Estimated extension cost: 60 MDPs x 2 lengths at size 30, about 1 to 2 minutes on CPU (estimate from the timings above, unrun).
