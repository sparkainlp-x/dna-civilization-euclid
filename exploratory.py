# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Exploratory, NOT scored. Diagnoses H3/H5 FAILs from prereg run."""
import json
import numpy as np
from sim import civ

out = {}
for name, base in (("A", 26610000), ("B", 26610100)):
    rng = np.random.default_rng(base+30)
    # H3 diagnosis: equal total storage. Codebook 128 dims.
    # Localized replication x4: 4 copies, lose 75% of storage units at random
    # -> a coordinate survives if >=1 copy survives.
    # Holographic oversampled: 512 equations (4x), keep 25% = 128 equations.
    v = rng.normal(size=128)
    H = rng.normal(size=(512, 128)) / np.sqrt(512)
    shards = H @ v
    keep = rng.choice(512, size=128, replace=False)
    rec_h = np.linalg.lstsq(H[keep], shards[keep], rcond=None)[0]
    survive = rng.random((4, 128)) < 0.25
    rec_l = np.where(survive.any(axis=0), v, 0.0)
    corr = lambda a: float(np.corrcoef(a, v)[0, 1])
    # H5 diagnosis: single shared attractor for ALL symbols vs per-symbol prototypes
    # reuse civ() diversity for per-symbol; single-attractor inline:
    rng2 = np.random.default_rng(base+4)
    N, K, d, T = 64, 16, 8, 200
    P = rng2.normal(size=(K, d))
    X = P[None] + rng2.normal(scale=0.3, size=(N, K, d))
    centre = P.mean(axis=0)
    for _ in range(T):
        X = X + rng2.normal(scale=0.05, size=X.shape)
        X = X + 0.8 * (centre[None, None] - X)
    C = X.mean(axis=0)
    div_single = float(np.mean([np.linalg.norm(C[i]-C[j])
                                for i in range(K) for j in range(i+1, K)]))
    _, _, div0 = civ(np.random.default_rng(base+4), 0.0, 0.0)
    out[name] = {
        "h3_equal_storage_4x_corr_holographic_keep25pct": corr(rec_h),
        "h3_equal_storage_4x_corr_localized_replication": corr(rec_l),
        "h3_localized_coord_survival_frac": float(survive.any(axis=0).mean()),
        "h5_diversity_single_attractor_alpha08": div_single,
        "h5_diversity_alpha0": div0,
        "h5_single_attractor_ratio": div_single/div0,
    }
print(json.dumps(out, indent=2))
with open("results_exploratory.json", "w") as f:
    json.dump(out, f, indent=2)
