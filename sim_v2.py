# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""V2 corrected design, prereg_v2.md frozen before this code.
Classical toy only: no DNA/genetics/consciousness/qualia/physics/eternity claim.
Reuses V1 arms (sim.run_set) on fresh seeds; replaces H3 (equal storage
budget holographic vs localized replication) and H5 (plural per-symbol
anchors vs single shared attractor). V1 8/10, H3/H5 FAILs kept untouched."""
import json
import numpy as np
from sim import civ, run_set


def h3_equal_budget(base):
    rng = np.random.default_rng(base + 3)
    dim, budget = 128, 512          # 4x redundancy, paid before loss, both arms
    v = rng.normal(size=dim)
    # Holographic arm: 512 projection equations stored, 75% lost, keep 128.
    H = rng.normal(size=(budget, dim)) / np.sqrt(budget)
    shards = H @ v
    keep = rng.choice(budget, size=budget // 4, replace=False)
    rec_h = np.linalg.lstsq(H[keep], shards[keep], rcond=None)[0]
    # Localized arm: 4 full copies stored (512 scalars), each stored scalar
    # survives with p=0.25; coordinate recovered iff >=1 copy survives.
    survive = rng.random((budget // dim, dim)) < 0.25
    rec_l = np.where(survive.any(axis=0), v, 0.0)
    corr = lambda a: float(np.corrcoef(a, v)[0, 1])
    ch, cl = corr(rec_h), corr(rec_l)
    return {
        "stored_scalars_each_arm": budget,
        "loss_frac_each_arm": 0.75,
        "corr_holographic_equal_budget": ch,
        "corr_localized_replication_equal_budget": cl,
        "localized_coord_survival_frac": float(survive.any(axis=0).mean()),
        "pass": ch > 0.90 and ch > cl + 0.10,
    }


def h5_plural_vs_single(base):
    # Paired streams: civ() consumes rng identically regardless of alpha,
    # and the single-attractor arm below replicates that consumption.
    _, _, div0 = civ(np.random.default_rng(base + 4), 0.0, 0.0)
    _, _, div_plural = civ(np.random.default_rng(base + 4), 0.80, 0.0)
    rng = np.random.default_rng(base + 4)
    N, K, d, T = 64, 16, 8, 200
    P = rng.normal(size=(K, d))
    X = P[None] + rng.normal(scale=0.3, size=(N, K, d))
    centre = P.mean(axis=0)
    for _ in range(T):
        X = X + rng.normal(scale=0.05, size=X.shape)
        X = X + 0.8 * (centre[None, None] - X)
    C = X.mean(axis=0)
    div_single = float(np.mean([np.linalg.norm(C[i] - C[j])
                                 for i in range(K) for j in range(i + 1, K)]))
    return {
        "diversity_alpha0": div0,
        "diversity_plural_anchors_alpha08": div_plural,
        "diversity_single_attractor_alpha08": div_single,
        "ratio_plural": div_plural / div0,
        "ratio_single": div_single / div0,
        "pass": div_plural / div0 > 0.80 and div_single / div0 < 0.10,
    }


def run_set_v2(base):
    r = run_set(base)               # H1,H2,H4,H6-H10 arms, fresh seeds
    r["H3"] = h3_equal_budget(base)
    r["H5"] = h5_plural_vs_single(base)
    r["score"] = int(sum(r[f"H{i}"]["pass"] for i in range(1, 11)))
    return r


if __name__ == "__main__":
    out = {"A": run_set_v2(26620000), "B": run_set_v2(26620100),
           "limits": "classical toy only; no DNA/genetics/consciousness/qualia/physics/eternity claim; zero external replication; V1 8/10 H3/H5 FAILs kept"}
    print(json.dumps(out, indent=2))
    with open("results_v2.json", "w") as f:
        json.dump(out, f, indent=2)
