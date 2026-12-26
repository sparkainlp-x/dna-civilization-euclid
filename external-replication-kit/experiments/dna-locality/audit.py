# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment D: paired locality CI audit. Classical toy only, no push.
Prereg: prereg.md (frozen before measuring)."""
import json, math, sys
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # vendored euclid.py (kit change, disclosed)
import numpy as np
from euclid import run

KW = dict(f=0.11, steps_per=6)
ARMS = {
    "coarse_cross": dict(metric="cross", final="coarse"),
    "coarse_euclid": dict(metric="euclid", final="coarse"),
    "fine_cross": dict(metric="cross", final="fine"),
    "fine_euclid": dict(metric="euclid", final="fine"),
    "scheduled": dict(metric="cross", schedule="scheduled"),
    "random_order": dict(metric="cross", schedule="random_order"),
    "static_final": dict(metric="cross", schedule="static_final"),
}

def boot_ci(diff, rng, nboot=4000):
    diff = np.asarray(diff, float); n = len(diff)
    means = diff[rng.integers(0, n, (nboot, n))].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(diff.mean()), float(lo), float(hi), float(diff.std(ddof=1) / math.sqrt(n))

def z_for_alpha(alpha):
    # Acklam inverse-normal approximation, adequate for reporting
    from statistics import NormalDist
    return NormalDist().inv_cdf(1 - alpha / 2)

def evaluate(seeds):
    vals = {k: np.array([run(s, **kw, **KW)["cryst"] for s in seeds])
            for k, kw in ARMS.items()}
    margins = {
        "coarse": vals["coarse_cross"] - vals["coarse_euclid"],
        "fine": vals["fine_cross"] - vals["fine_euclid"],
        "diff_of_margins": (vals["coarse_cross"] - vals["coarse_euclid"])
                           - (vals["fine_cross"] - vals["fine_euclid"]),
        "sched_minus_random": vals["scheduled"] - vals["random_order"],
        "static_minus_sched": vals["static_final"] - vals["scheduled"],
    }
    rng = np.random.default_rng(20261226)
    m = {}
    for k, d in margins.items():
        mean, lo, hi, se = boot_ci(d, rng)
        m[k] = dict(mean=mean, ci95=[lo, hi], se=se,
                    win_rate=float(np.mean(d > 0)))
    claims = {
        "D1": m["coarse"]["mean"] >= 0.08 and m["coarse"]["ci95"][0] > 0.03,
        "D2": m["fine"]["mean"] >= 0.02 and m["fine"]["ci95"][0] > 0,
        "D3": (m["coarse"]["mean"] > m["fine"]["mean"] + 0.03
               and m["diff_of_margins"]["ci95"][0] > 0),
        "D4": m["static_minus_sched"]["mean"] >= -0.005,
        "D5": (m["sched_minus_random"]["mean"] >= 0.01
               and m["sched_minus_random"]["ci95"][0] > 0),
    }
    return dict(arm_means={k: float(v.mean()) for k, v in vals.items()},
                margins=m, claims=claims, passed=int(sum(claims.values())))

if __name__ == "__main__":
    out = {}
    for name, seeds in [("primary", range(2026126701, 2026126893)),
                        ("robustness", range(2026127701, 2026127893))]:
        out[name] = evaluate(seeds)
        r = out[name]
        print(name, {k: round(v, 3) for k, v in r["arm_means"].items()})
        for k, v in r["margins"].items():
            print(f"  {k}: mean {v['mean']:.4f} CI95 [{v['ci95'][0]:.4f},"
                  f" {v['ci95'][1]:.4f}] se {v['se']:.4f} win {v['win_rate']:.3f}")
        print(" ", r["claims"], r["passed"], "/5")

    # Exploratory family-wise note (prereg-labelled, not a claim).
    # Repo prereg claim slots: v0.1 8, v0.2 6, v0.3 8, v0.4-v0.14 10 each
    # (11 versions; v0.12/v0.14 restate 8/9 unchanged + corrected claims).
    slots = 8 + 6 + 8 + 11 * 10
    fw = {"versions": 14, "claim_slots_per_set": slots,
          "claim_tests_both_sets": 2 * slots}
    floors = {"coarse": 0.03, "fine": 0.0, "diff_of_margins": 0.0,
              "sched_minus_random": 0.0}
    for label, denom in [("per_set", slots), ("both_sets", 2 * slots)]:
        alpha = 0.05 / denom; z = z_for_alpha(alpha)
        survive, detail = 0, {}
        for sname in ("primary", "robustness"):
            for mk, floor in floors.items():
                mm = out[sname]["margins"][mk]
                lo = mm["mean"] - z * mm["se"]
                ok = lo > floor; survive += ok
                detail[f"{sname}:{mk}"] = dict(adj_lower=float(lo), floor=floor,
                                               survives=bool(ok))
        fw[label] = dict(alpha=alpha, z=z, survive=f"{survive}/8", detail=detail)
        print(f"family-wise {label}: alpha {alpha:.2e} z {z:.2f} "
              f"survive {survive}/8")
    out["family_wise_exploratory"] = fw
    with open("results.json", "w") as f:
        json.dump(out, f, indent=1)
    print("wrote results.json")
