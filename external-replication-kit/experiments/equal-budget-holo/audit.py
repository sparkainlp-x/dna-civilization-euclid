# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment C: equal-budget holographic recreation audit.

Classical toy only. Prereg frozen in prereg.md before this code ran.
Run: python3 audit.py  -> writes results.json, prints summary.
"""
import json
import numpy as np

M = 32          # pattern dimension
B_BIAS = 0.5    # common bias added to every stored scalar
SIGMA = 0.5     # storage noise per scalar
LAMBDA = 1.0    # ridge lambda, preregistered
PRIMARY = list(range(2026124701, 2026124829))     # 128 seeds
ROBUST = list(range(2026125701, 2026125829))      # 128 seeds
BOOT_SEED = 20261226
N_BOOT = 4000


def survivors(rng, n_nodes, frac):
    """Boolean keep-mask; exactly round(frac*n) nodes destroyed uniformly."""
    n_destroy = int(round(frac * n_nodes))
    keep = np.ones(n_nodes, dtype=bool)
    if n_destroy:
        keep[rng.choice(n_nodes, size=n_destroy, replace=False)] = False
    return keep


def rmse(p, p_hat):
    return float(np.sqrt(np.mean((p_hat - p) ** 2)))


def arm_fragment(p, rng, frac, n_nodes=128):
    coords = np.arange(n_nodes) % M
    stored = p[coords] + B_BIAS + rng.normal(0, SIGMA, n_nodes)
    keep = survivors(rng, n_nodes, frac)
    p_hat = np.zeros(M)
    for j in range(M):
        vals = stored[keep & (coords == j)]
        if len(vals):
            p_hat[j] = vals.mean() - B_BIAS
    return rmse(p, p_hat)


def arm_holo_full(p, rng, frac, n_nodes=4):
    stored = p[None, :] + B_BIAS + rng.normal(0, SIGMA, (n_nodes, M))
    keep = survivors(rng, n_nodes, frac)
    if not keep.any():
        return rmse(p, np.zeros(M))
    return rmse(p, stored[keep].mean(axis=0) - B_BIAS)


def arm_projection(p, rng, frac, n_nodes=128):
    A = rng.normal(0, 1.0 / np.sqrt(M), (n_nodes, M))
    y = A @ p + B_BIAS + rng.normal(0, SIGMA, n_nodes)
    keep = survivors(rng, n_nodes, frac)
    A_k, y_k = A[keep], y[keep] - B_BIAS
    if len(y_k) == 0:
        return rmse(p, np.zeros(M))
    p_hat = np.linalg.solve(A_k.T @ A_k + LAMBDA * np.eye(M), A_k.T @ y_k)
    return rmse(p, p_hat)


def arm_shard(p, rng, frac, n_nodes=32, shard=4):
    subsets = np.array([rng.choice(M, size=shard, replace=False)
                        for _ in range(n_nodes)])
    stored = p[subsets] + B_BIAS + rng.normal(0, SIGMA, (n_nodes, shard))
    keep = survivors(rng, n_nodes, frac)
    p_hat = np.zeros(M)
    for j in range(M):
        vals = stored[keep][subsets[keep] == j]
        if len(vals):
            p_hat[j] = vals.mean() - B_BIAS
    return rmse(p, p_hat)


ARMS = {
    "fragment_B128": lambda p, rng, f: arm_fragment(p, rng, f, 128),
    "holo_full_B128": lambda p, rng, f: arm_holo_full(p, rng, f, 4),
    "holo_projection_B128": arm_projection,
    "holo_shard_B128": arm_shard,
    "single_fragment_B32_UNEQUAL_ref": lambda p, rng, f: arm_fragment(p, rng, f, 32),
    "original_holo_B4096_UNEQUAL_ref": lambda p, rng, f: arm_holo_full(p, rng, f, 128),
}


def run_arm(arm_name, seeds, frac):
    """Per-seed RMSEs; pattern paired by seed, arm sub-stream spawned."""
    out = []
    arm_index = list(ARMS).index(arm_name)
    for s in seeds:
        ss = np.random.SeedSequence(s)
        pattern_ss, arm_ss = ss.spawn(2)
        p = np.random.default_rng(pattern_ss).normal(0, 1, M)
        # offset arm stream per arm so arms don't share noise draws
        rng = np.random.default_rng(
            np.random.SeedSequence(arm_ss.entropy, spawn_key=(arm_index,)))
        out.append(ARMS[arm_name](p, rng, frac))
    return np.array(out)


def median_ci(values, boot_rng):
    med = float(np.median(values))
    boots = [np.median(values[boot_rng.integers(0, len(values), len(values))])
             for _ in range(N_BOOT)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return med, float(lo), float(hi)


def main():
    boot_rng = np.random.default_rng(BOOT_SEED)
    results = {"meta": {
        "experiment": "C equal-budget holographic recreation audit",
        "toy_only": True, "M": M, "bias": B_BIAS, "sigma": SIGMA,
        "ridge_lambda": LAMBDA, "budget_scalars_equal_arms": 128,
        "primary_seeds": [PRIMARY[0], PRIMARY[-1]],
        "robustness_seeds": [ROBUST[0], ROBUST[-1]],
        "n_seeds_per_set": len(PRIMARY), "bootstrap_resamples": N_BOOT,
    }, "arms": {}, "claims": {}, "sweep_exploratory": {}}

    medians = {}  # (set_name, frac, arm) -> median
    for set_name, seeds in [("primary", PRIMARY), ("robustness", ROBUST)]:
        for frac in (0.75, 0.50):
            for arm in ARMS:
                vals = run_arm(arm, seeds, frac)
                med, lo, hi = median_ci(vals, boot_rng)
                medians[(set_name, frac, arm)] = med
                results["arms"].setdefault(arm, {})[f"{set_name}_{int(frac*100)}pct"] = {
                    "median_rmse": med, "ci95_median": [lo, hi],
                    "mean_rmse": float(vals.mean()),
                    "iqr_rmse": [float(np.percentile(vals, 25)),
                                 float(np.percentile(vals, 75))],
                }
                print(f"{set_name:11s} destroy {int(frac*100):2d}%  "
                      f"{arm:38s} median {med:.3f}  CI [{lo:.3f}, {hi:.3f}]")

    def both(fn):
        return all(fn(s) for s in ("primary", "robustness"))

    frag75 = lambda s: medians[(s, 0.75, "fragment_B128")]
    full75 = lambda s: medians[(s, 0.75, "holo_full_B128")]
    best_dist75 = lambda s: min(medians[(s, 0.75, "holo_projection_B128")],
                                medians[(s, 0.75, "holo_shard_B128")])
    claims = {
        "C1_holo_full_worse_than_fragment_75pct":
            both(lambda s: full75(s) > frag75(s)),
        "C2_projection_or_shard_beats_fragment_by_0.05_75pct":
            both(lambda s: best_dist75(s) <= frag75(s) - 0.05),
        "C3_original_unequal_holo_rmse_le_0.12_75pct":
            both(lambda s: medians[(s, 0.75, "original_holo_B4096_UNEQUAL_ref")] <= 0.12),
        "C4_fragment_le_holo_full_50pct":
            both(lambda s: medians[(s, 0.50, "fragment_B128")]
                 <= medians[(s, 0.50, "holo_full_B128")]),
    }
    results["claims"] = claims
    results["claim_detail"] = {
        s: {
            "fragment_75": frag75(s), "holo_full_75": full75(s),
            "projection_75": medians[(s, 0.75, "holo_projection_B128")],
            "shard_75": medians[(s, 0.75, "holo_shard_B128")],
            "best_distributed_margin_vs_fragment_75": frag75(s) - best_dist75(s),
            "original_holo_75": medians[(s, 0.75, "original_holo_B4096_UNEQUAL_ref")],
            "fragment_50": medians[(s, 0.50, "fragment_B128")],
            "holo_full_50": medians[(s, 0.50, "holo_full_B128")],
        } for s in ("primary", "robustness")}
    print("\nClaims (PASS only if both seed sets):")
    for k, v in claims.items():
        print(f"  {k}: {'PASS' if v else 'FAIL (kept)'}")
    print(f"  Score: {sum(claims.values())}/4")

    # Exploratory sweep; best distributed arm chosen by primary 75%.
    best_arm = min(("holo_projection_B128", "holo_shard_B128"),
                   key=lambda a: medians[("primary", 0.75, a)])
    results["sweep_exploratory"]["best_distributed_arm_by_primary_75"] = best_arm
    for arm in ("fragment_B128", "holo_full_B128", best_arm):
        row = {}
        for frac in (0.0, 0.25, 0.50, 0.75, 0.90):
            vals = run_arm(arm, PRIMARY, frac)
            med, lo, hi = median_ci(vals, boot_rng)
            row[f"{int(frac*100)}pct"] = {"median_rmse": med, "ci95_median": [lo, hi]}
        results["sweep_exploratory"][arm] = row
        print("sweep", arm, {k: round(v["median_rmse"], 3) for k, v in row.items()})

    with open("results.json", "w") as f:
        json.dump(results, f, indent=1)
    print("\nwrote results.json")


if __name__ == "__main__":
    main()
