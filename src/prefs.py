"""Numpy reimplementation of partial return and regret preference learning on random delivery-style gridworlds.

Written from the paper text (arXiv 2206.02231v3); no code from the unlicensed authors' repository is copied here.
"""
import numpy as np
from scipy.optimize import minimize

ROAD, GOOD, BAD, FAIL, SUCCESS = range(5)
N_FEAT = 5
GAMMA = 0.99
MOVES = ((-1, 0), (1, 0), (0, -1), (0, 1))


def make_mdp(seed):
    rng = np.random.default_rng(seed)
    h, w = int(rng.choice([5, 6, 10])), int(rng.choice([3, 6, 10, 15]))
    n = h * w
    types = np.full(n, ROAD)
    cells = rng.permutation(n)
    types[cells[0]] = SUCCESS
    rest = cells[1:]
    for kind, fracs in ((FAIL, [0, 0.1, 0.3]), (BAD, [0, 0.1, 0.5, 0.8]), (GOOD, [0, 0.1, 0.2])):
        free = rest[types[rest] == ROAD]
        k = int(round(float(rng.choice(fracs)) * len(free)))
        types[free[:k]] = kind
        rest = rng.permutation(rest)
    if not np.any(types < FAIL):
        types[cells[1]] = ROAD
    w_true = np.array([-1.0, 1.0, float(rng.choice([-2, -5, -10])),
                       float(rng.choice([-5, -10, -50])), float(rng.choice([0, 1, 5, 10, 50]))])
    absorb = n
    nxt = np.full((n + 1, 4), absorb)
    feat = np.zeros((n + 1, 4, N_FEAT))
    for s in range(n):
        if types[s] >= FAIL:
            continue
        r, c = divmod(s, w)
        for a, (dr, dc) in enumerate(MOVES):
            rr, cc = min(max(r + dr, 0), h - 1), min(max(c + dc, 0), w - 1)
            t = rr * w + cc
            feat[s, a, types[t]] = 1.0
            nxt[s, a] = absorb if types[t] >= FAIL else t
    starts = np.flatnonzero(types < FAIL)
    return {"seed": seed, "h": h, "w": w, "types": types, "w_true": w_true, "next": nxt, "feat": feat, "starts": starts}


def value_iteration(mdp, w, tol=1e-9, max_iter=20000):
    r = mdp["feat"] @ w
    v = np.zeros(len(r))
    for _ in range(max_iter):
        q = r + GAMMA * v[mdp["next"]]
        v_new = q.max(axis=1)
        v_new[-1] = 0.0
        if np.max(np.abs(v_new - v)) < tol:
            v = v_new
            break
        v = v_new
    return v, r + GAMMA * v[mdp["next"]]


def maxent_optimal_policy(q):
    tol = 1e-6 * max(1.0, float(np.max(np.abs(q))))
    best = q >= q.max(axis=1, keepdims=True) - tol
    return best / best.sum(axis=1, keepdims=True)


def _transition(mdp, pi):
    n = len(pi)
    p = np.zeros((n, n))
    for a in range(4):
        np.add.at(p, (np.arange(n), mdp["next"][:, a]), pi[:, a])
    p[-1, :] = 0.0
    return p


def successor_features(mdp, pi):
    phi = np.einsum("sa,saf->sf", pi, mdp["feat"])
    phi[-1] = 0.0
    return np.linalg.solve(np.eye(len(pi)) - GAMMA * _transition(mdp, pi), phi)


def policy_value(mdp, pi, w):
    return successor_features(mdp, pi) @ w


def normalized_return(mdp, w_learned):
    w_true = mdp["w_true"]
    s0 = mdp["starts"]
    v_star = value_iteration(mdp, w_true)[0][s0].mean()
    uniform = np.full((len(mdp["next"]), 4), 0.25)
    v_unif = policy_value(mdp, uniform, w_true)[s0].mean()
    pi = maxent_optimal_policy(value_iteration(mdp, w_learned)[1])
    v_pi = policy_value(mdp, pi, w_true)[s0].mean()
    denom = v_star - v_unif
    return 1.0 if abs(denom) < 1e-9 else float((v_pi - v_unif) / denom)


def sample_segments(mdp, n_pairs, length, rng):
    """Each segment: uniformly random non-terminal start and `length` uniformly random actions."""
    out = []
    for _ in range(2 * n_pairs):
        s = int(rng.choice(mdp["starts"]))
        s0, phi = s, np.zeros(N_FEAT)
        for t in range(length):
            a = int(rng.integers(4))
            phi += GAMMA ** t * mdp["feat"][s, a]
            s = int(mdp["next"][s, a])
        out.append((s0, phi, s))
    seg = lambda k: (np.array([x[0] for x in out[k::2]]), np.array([x[1] for x in out[k::2]]), np.array([x[2] for x in out[k::2]]))
    return seg(0), seg(1), GAMMA ** length


def noiseless_labels(mdp, pairs, model):
    (a0, aphi, aend), (b0, bphi, bend), disc = pairs
    w = mdp["w_true"]
    if model == "partial_return":
        score_a, score_b = aphi @ w, bphi @ w
    else:
        v = value_iteration(mdp, w)[0]
        score_a = -(v[a0] - aphi @ w - disc * v[aend])
        score_b = -(v[b0] - bphi @ w - disc * v[bend])
    diff = score_a - score_b
    y = np.where(diff > 1e-9, 1.0, np.where(diff < -1e-9, 0.0, 0.5))
    return y


def input_policy_features(mdp, k=50, seed=0):
    rng = np.random.default_rng(seed)
    psis = []
    for _ in range(k):
        w = rng.uniform(-1, 1, N_FEAT)
        psis.append(successor_features(mdp, maxent_optimal_policy(value_iteration(mdp, w)[1])))
    return np.stack(psis)


def _smooth_v(psis, w, temp):
    x = psis @ w / temp
    m = x.max(axis=0)
    e = np.exp(x - m)
    z = e.sum(axis=0)
    p = e / z
    return temp * (m + np.log(z)), np.einsum("ks,ksf->sf", p, psis)


def fit_reward(pairs, y, model, psis=None, temp=0.5, bound=50.0):
    (a0, aphi, aend), (b0, bphi, bend), disc = pairs

    def loss(w):
        if model == "partial_return":
            logit = (aphi - bphi) @ w
            g_logit = aphi - bphi
        else:
            v, gv = _smooth_v(psis, w, temp)
            reg_a = v[a0] - aphi @ w - disc * v[aend]
            reg_b = v[b0] - bphi @ w - disc * v[bend]
            logit = reg_b - reg_a
            g_logit = (gv[b0] - bphi - disc * gv[bend]) - (gv[a0] - aphi - disc * gv[aend])
        p = 1.0 / (1.0 + np.exp(-np.clip(logit, -500, 500)))
        eps = 1e-12
        nll = -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))
        grad = -np.mean(((y - p))[:, None] * g_logit, axis=0)
        return nll, grad

    res = minimize(loss, np.zeros(N_FEAT), jac=True, method="L-BFGS-B",
                   bounds=[(-bound, bound)] * N_FEAT, options={"maxiter": 300})
    return res.x


def subset(pairs, n):
    (a0, aphi, aend), (b0, bphi, bend), disc = pairs
    return (a0[:n], aphi[:n], aend[:n]), (b0[:n], bphi[:n], bend[:n]), disc


def pr_tie_fraction(mdp, pairs):
    return float(np.mean(noiseless_labels(mdp, pairs, "partial_return") == 0.5))


def run_mdp(seed, sizes, length, pool_seed_offset=0):
    """Returns per-size normalized returns for both models on one MDP, plus the partial-return tie fraction."""
    mdp = make_mdp(seed)
    rng = np.random.default_rng([seed, length, pool_seed_offset])
    pool = sample_segments(mdp, max(sizes), length, rng)
    psis = input_policy_features(mdp, seed=seed)
    rows = []
    for n in sizes:
        pairs = subset(pool, n)
        rec = {"seed": seed, "size": n, "length": length, "pr_tie_fraction": pr_tie_fraction(mdp, pairs)}
        for model in ("partial_return", "regret"):
            y = noiseless_labels(mdp, pairs, model)
            w = fit_reward(pairs, y, model, psis=psis)
            rec[model] = normalized_return(mdp, w)
        rows.append(rec)
    return rows
