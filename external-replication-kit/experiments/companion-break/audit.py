# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Companion break tests. Classical toys only. Prereg: prereg.md (frozen first).

1. Role-shuffled triad excess at matched eta=0.05 (alignment shuffle,
   cross-run shuffle, label-shuffle identity control).
2. Budget-swap under strictly clamped stored scalars (exact counts).
Hash-mismatch is tested against run_replication.py (see test_companion.py).
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PRIMARY = list(range(2026128701, 2026128829))
ROBUST = list(range(2026129701, 2026129829))
N_AGENTS = 128
STEPS = 60
SIGMA = 0.03
ETA = 0.05


# ---------- 1. triad role shuffle ----------

def triad_run(rng, observer, calibrator, healer, healthy=None,
              c_override=None):
    """role_ablation eta_matched; healthy/c_override implement shuffles.

    c_override: callable(step, rng_shape) -> c array replacing own c for
    the healer pull only (cross-run shuffle). Returns (median|x|, c_traj).
    """
    x = rng.normal(1.0, 0.25, N_AGENTS)
    w = np.full((N_AGENTS, 3), 1.0 / 3.0)
    bias = np.array([0.0, 0.0, 1.0])
    healthy = np.array([0.5, 0.5, 0.0]) if healthy is None else healthy
    c_traj = []
    for step in range(STEPS):
        readings = bias[None, :] + rng.normal(0, SIGMA, (N_AGENTS, 3))
        c = np.sum(w * readings, axis=1)
        c_traj.append(c.copy())
        if calibrator:
            if observer:
                w = w + ETA * (healthy[None, :] - w)
            else:
                disagree = np.abs(readings - c[:, None])
                w = w * np.exp(-0.05 * disagree)
                w = w / w.sum(axis=1, keepdims=True)
            x = x - 0.01 * (x - c)
        if healer:
            target = c_override[step] if c_override is not None else c
            x = x - 0.05 * (x - target)
        x = x + rng.normal(0, 0.001, N_AGENTS)
    return float(np.median(np.abs(x))), c_traj


CONDS = {"baseline": (False, False, False),
         "observer": (True, False, False),
         "calibrator": (False, True, False),
         "healer": (False, False, True),
         "triad": (True, True, True)}


def excess_from(errs):
    med = {k: float(np.median(v)) for k, v in errs.items()}
    eff = {k: float(np.log(med["baseline"] / med[k])) for k in CONDS}
    singles = eff["observer"] + eff["calibrator"] + eff["healer"]
    return med, eff, eff["triad"] - singles


def triad_family(seeds):
    errs = {c: [] for c in CONDS}
    align_err, cross_err = [], []
    # first pass: unshuffled triad c trajectories for cross-run pairing
    trajs = []
    for s in seeds:
        for c, flags in CONDS.items():
            e, traj = triad_run(np.random.default_rng(s), *flags)
            errs[c].append(e)
            if c == "triad":
                trajs.append(traj)
    perm = np.random.default_rng(seeds[0] + 777).permutation(len(seeds))
    fixed = np.where(perm == np.arange(len(seeds)))[0]
    if len(fixed) == 1:  # swap the lone fixed point with its neighbour
        j = (fixed[0] + 1) % len(seeds)
        perm[fixed[0]], perm[j] = perm[j], perm[fixed[0]]
    elif len(fixed) > 1:  # rotate fixed points among themselves
        perm[fixed] = np.roll(perm[fixed], 1)
    assert not np.any(perm == np.arange(len(seeds))), "pairing not deranged"
    for i, s in enumerate(seeds):
        rng_h = np.random.default_rng(s + 555)
        healthy = np.array([0.5, 0.0, 0.5]) if rng_h.random() < 0.5 \
            else np.array([0.0, 0.5, 0.5])
        e, _ = triad_run(np.random.default_rng(s), True, True, True,
                         healthy=healthy)
        align_err.append(e)
        e, _ = triad_run(np.random.default_rng(s), True, True, True,
                         c_override=trajs[perm[i]])
        cross_err.append(e)
    med, eff, excess = excess_from(errs)
    out = {"median_err": med, "log_effects": eff, "excess_unshuffled": excess}
    for name, arr in [("alignment", align_err), ("cross_run", cross_err)]:
        e2 = dict(errs); e2["triad"] = arr
        _, _, ex = excess_from(e2)
        out[f"excess_{name}_shuffled"] = ex
        out[f"median_err_triad_{name}"] = float(np.median(arr))
        out[f"triad_err_iqr_{name}"] = [float(np.percentile(arr, 25)),
                                        float(np.percentile(arr, 75))]
    out["triad_err_iqr_unshuffled"] = [
        float(np.percentile(errs["triad"], 25)),
        float(np.percentile(errs["triad"], 75))]
    out["excess_label_shuffled"] = excess  # identity control, by construction
    out["claims"] = {
        "R1_unshuffled_gt_0.80": excess > 0.80,
        "R2_alignment_collapses": (
            out["excess_alignment_shuffled"] <= 0.25
            and excess - out["excess_alignment_shuffled"] >= 0.75),
        "R3_cross_run_collapses": out["excess_cross_run_shuffled"] <= 0.25,
        "R4_label_identity": abs(out["excess_label_shuffled"] - excess) <= 1e-9,
    }
    return out


# ---------- 2. budget swap, strictly clamped ----------

M, B_BIAS, SIG = 32, 0.5, 0.5


def _survivors(rng, n_nodes, frac=0.75):
    keep = np.ones(n_nodes, dtype=bool)
    k = int(round(frac * n_nodes))
    if k:
        keep[rng.choice(n_nodes, size=k, replace=False)] = False
    return keep


def arm_fragment(p, rng, n_nodes):
    coords = np.arange(n_nodes) % M
    stored = p[coords] + B_BIAS + rng.normal(0, SIG, n_nodes)
    assert stored.size == n_nodes
    keep = _survivors(rng, n_nodes)
    p_hat = np.zeros(M)
    for j in range(M):
        vals = stored[keep & (coords == j)]
        if len(vals):
            p_hat[j] = vals.mean() - B_BIAS
    return float(np.sqrt(np.mean((p_hat - p) ** 2))), stored.size


def arm_holo(p, rng, n_nodes):
    stored = p[None, :] + B_BIAS + rng.normal(0, SIG, (n_nodes, M))
    assert stored.size == n_nodes * M
    keep = _survivors(rng, n_nodes)
    if not keep.any():
        return float(np.sqrt(np.mean(p ** 2))), stored.size
    p_hat = stored[keep].mean(axis=0) - B_BIAS
    return float(np.sqrt(np.mean((p_hat - p) ** 2))), stored.size


BUDGET_ARMS = {  # name -> (fn, nodes, exact stored scalars)
    "fragment_B128": (arm_fragment, 128, 128),
    "holo_B128": (arm_holo, 4, 128),
    "fragment_B4096": (arm_fragment, 4096, 4096),
    "holo_B4096": (arm_holo, 128, 4096),
}


def budget_family(seeds):
    med, counts = {}, {}
    for idx, (name, (fn, nodes, exact)) in enumerate(BUDGET_ARMS.items()):
        vals, seen = [], set()
        for s in seeds:
            ss = np.random.SeedSequence(s)
            p_ss, a_ss = ss.spawn(2)
            p = np.random.default_rng(p_ss).normal(0, 1, M)
            rng = np.random.default_rng(
                np.random.SeedSequence(a_ss.entropy, spawn_key=(idx,)))
            v, n = fn(p, rng, nodes)
            vals.append(v); seen.add(n)
        med[name] = float(np.median(vals))
        counts[name] = sorted(seen)
        assert seen == {exact}, (name, seen, exact)
    claims = {
        "B1_holo_B4096_le_0.12": med["holo_B4096"] <= 0.12,
        "B2_holo_B128_ge_0.35": med["holo_B128"] >= 0.35,
        "B3_fragment_B4096_le_0.20": med["fragment_B4096"] <= 0.20,
        "B4_exact_counts": counts["fragment_B128"] == counts["holo_B128"] == [128]
        and counts["fragment_B4096"] == counts["holo_B4096"] == [4096],
    }
    return {"median_rmse": med, "stored_scalar_counts": counts,
            "claims": claims}


def run_set(seeds):
    return {"triad_shuffle": triad_family(seeds),
            "budget_swap": budget_family(seeds)}


def main():
    result = {}
    for label, seeds in [("primary", PRIMARY), ("robustness", ROBUST)]:
        r = run_set(seeds)
        result[label] = r
        t, b = r["triad_shuffle"], r["budget_swap"]
        print(label, "excess unshuffled", round(t["excess_unshuffled"], 3),
              "alignment", round(t["excess_alignment_shuffled"], 3),
              "cross-run", round(t["excess_cross_run_shuffled"], 3),
              t["claims"])
        print(label, "budget medians",
              {k: round(v, 3) for k, v in b["median_rmse"].items()},
              b["claims"])
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(result, f, indent=1, default=float)
    print("wrote results.json")


if __name__ == "__main__":
    main()
