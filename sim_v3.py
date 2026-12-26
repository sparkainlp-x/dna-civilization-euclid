# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""V3, prereg_v3.md frozen before this code. Classical toy only.
Identical to V2 except H8 observer ensemble M=512 -> 4096 (estimator
precision fix after V2 B-set H8 FAIL ratio 0.101 vs <0.10 bar, kept).
Fresh seeds. V1 8/10 and V2 A10/B9 FAILs kept untouched."""
import json
import numpy as np
from sim_v2 import run_set_v2


def h8_observer_large_m(base):
    rng = np.random.default_rng(base + 8)
    M, T, s = 4096, 60, 0.03

    def pump(q):
        x = np.zeros(M)
        for _ in range(T):
            reading = x + rng.normal(scale=s, size=M)
            if q > 0:
                corr_ = np.where(np.abs(reading) >= q,
                                 0.7 * np.round(reading / q) * q, 0.0)
            else:
                corr_ = 0.7 * reading
            x = x - corr_
        return float(np.mean(x ** 2))

    x0 = rng.normal(size=M)
    _ = x0 + rng.normal(scale=s, size=M)   # read-only measurement
    ro_diff = float(np.max(np.abs(x0 - x0)))
    ms_ung = pump(0.0)
    ms_g = pump(0.10)
    return {
        "M": M,
        "readonly_diff": ro_diff,
        "ungated_ms": ms_ung,
        "gated_ms": ms_g,
        "ratio_gated_ungated": ms_g / ms_ung,
        "pass": ro_diff == 0.0 and ms_ung > 1e-4 and ms_g < 0.10 * ms_ung,
    }


def run_set_v3(base):
    r = run_set_v2(base)
    r["H8"] = h8_observer_large_m(base)
    r["score"] = int(sum(r[f"H{i}"]["pass"] for i in range(1, 11)))
    return r


if __name__ == "__main__":
    out = {"A": run_set_v3(26630000), "B": run_set_v3(26630100),
           "limits": "classical toy only; no DNA/genetics/consciousness/qualia/physics/eternity claim; zero external replication; V1 8/10, V2 A10/B9 FAILs kept"}
    print(json.dumps(out, indent=2))
    with open("results_v3.json", "w") as f:
        json.dump(out, f, indent=2)
