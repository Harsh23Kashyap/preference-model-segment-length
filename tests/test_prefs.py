import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import prefs  # noqa: E402
import analyze_extension  # noqa: E402
import run_extension  # noqa: E402


def test_mdp_is_deterministic_per_seed():
    a, b = prefs.make_mdp(5), prefs.make_mdp(5)
    assert np.array_equal(a["types"], b["types"]) and np.array_equal(a["w_true"], b["w_true"])


def test_true_reward_is_near_optimal():
    mdp = prefs.make_mdp(3)
    assert prefs.normalized_return(mdp, mdp["w_true"]) == pytest.approx(1.0, abs=1e-6)


def test_regret_of_optimal_segment_is_zero():
    mdp = prefs.make_mdp(4)
    v, q = prefs.value_iteration(mdp, mdp["w_true"])
    s = int(mdp["starts"][0])
    a = int(np.argmax(q[s]))
    regret = v[s] - (mdp["feat"][s, a] @ mdp["w_true"] + prefs.GAMMA * v[mdp["next"][s, a]])
    assert abs(regret) < 1e-6


def test_labels_are_in_range():
    mdp = prefs.make_mdp(2)
    pairs = prefs.sample_segments(mdp, 20, 3, np.random.default_rng(0))
    for model in ("partial_return", "regret"):
        assert set(np.unique(prefs.noiseless_labels(mdp, pairs, model))) <= {0.0, 0.5, 1.0}


def test_runner_refuses_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    monkeypatch.setattr(run_extension, "EVAL_SEEDS", range(0, 1))
    run_extension.main(str(tmp_path))
    with pytest.raises(FileExistsError):
        run_extension.main(str(tmp_path))


def test_runner_refuses_broken_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_extension.main(str(tmp_path))


def test_analysis_verdicts():
    rows = []
    for s in range(30):
        rows.append({"seed": s, "length": 3, "regret": 1.0, "partial_return": 0.0, "pr_tie_fraction": 0.3})
        rows.append({"seed": s, "length": 10, "regret": 1.0, "partial_return": 0.5 + s / 100, "pr_tie_fraction": 0.1})
    assert analyze_extension.analyze(rows)["verdict"] == "supported"
    for r in rows:
        r["partial_return"] = 0.0
    assert analyze_extension.analyze(rows)["verdict"].startswith("inconclusive")
