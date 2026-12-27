# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""R3 closure attempt: seed-specific truth. Classical toys only.
Prereg: prereg.md (frozen first, sha256 in prereg.sha256).
Companion-break R3 FAIL stays untouched; this is a new version.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PRIMARY = list(range(2026130101, 2026130229))
ROBUST = list(range(2026131101, 2026131229))
N_AGENTS, STEPS, SIGMA, ETA = 128, 60, 0.03, 0.05
CONDS = {"baseline": (False, False, False), "observer": (True, False, False),
         "calibrator": (False, True, False), "healer": (False, False, True),
         "triad": (True, True, True)}


def mu_of(seed, seed_specific):
    if not seed_specific:
        return 0.0
    return float(np.random.default_rng(seed + 424242).normal(0, 0.5))


def triad_run(rng, observer, calibrator, healer, mu, healthy=None,
              c_override=None):
    x = rng.normal(mu + 1.0, 0.25, N_AGENTS)
    w = np.full((N_AGENTS, 3), 1.0 / 3.0)
    bias = np.array([0.0, 0.0, 1.0])
    healthy = np.array([0.5, 0.5, 0.0]) if healthy is None else healthy
    c_traj = []
    for step in range(STEPS):
        readings = mu + bias[None, :] + rng.normal(0, SIGMA, (N_AGENTS, 3))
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
    return float(np.median(np.abs(x - mu))), c_traj


def excess_from(errs):
    med = {k: float(np.median(v)) for k, v in errs.items()}
    eff = {k: float(np.log(med["baseline"] / med[k])) for k in CONDS}
    singles = eff["observer"] + eff["calibrator"] + eff["healer"]
    return med, eff, eff["triad"] - singles


def run_family(seeds, seed_specific=True):
    errs = {c: [] for c in CONDS}
    trajs, mus = [], []
    for s in seeds:
        mu = mu_of(s, seed_specific)
        mus.append(mu)
        for c, flags in CONDS.items():
            e, traj = triad_run(np.random.default_rng(s), *flags, mu)
            errs[c].append(e)
            if c == "triad":
                trajs.append(traj)
    order = np.random.default_rng(seeds[0] + 777).permutation(len(seeds))
    perm = np.empty(len(seeds), dtype=int)  # true derangement by rotation
    perm[order] = np.roll(order, 1)
    assert not np.any(perm == np.arange(len(seeds)))
    align_err, cross_err = [], []
    for i, s in enumerate(seeds):
        rng_h = np.random.default_rng(s + 555)
        healthy = np.array([0.5, 0.0, 0.5]) if rng_h.random() < 0.5 \
            else np.array([0.0, 0.5, 0.5])
        e, _ = triad_run(np.random.default_rng(s), True, True, True, mus[i],
                         healthy=healthy)
        align_err.append(e)
        e, _ = triad_run(np.random.default_rng(s), True, True, True, mus[i],
                         c_override=trajs[perm[i]])
        cross_err.append(e)
    med, eff, excess = excess_from(errs)
    out = {"seed_specific": seed_specific, "mu_sd": float(np.std(mus)),
           "median_err": med, "log_effects": eff,
           "excess_unshuffled": excess}
    for name, arr in [("alignment", align_err), ("cross_run", cross_err)]:
        e2 = dict(errs); e2["triad"] = arr
        _, _, ex = excess_from(e2)
        out[f"excess_{name}_shuffled"] = ex
        out[f"median_err_triad_{name}"] = float(np.median(arr))
    out["excess_label_shuffled"] = excess
    return out


def run_set(seeds):
    ss = run_family(seeds, seed_specific=True)
    ct = run_family(seeds, seed_specific=False)
    claims = {
        "S1_unshuffled_gt_0.80": ss["excess_unshuffled"] > 0.80,
        "S2_alignment_collapses": (
            ss["excess_alignment_shuffled"] <= 0.25
            and ss["excess_unshuffled"] - ss["excess_alignment_shuffled"] >= 0.75),
        "S3_cross_run_collapses_seed_specific": (
            ss["excess_cross_run_shuffled"] <= 0.25
            and ss["excess_unshuffled"] - ss["excess_cross_run_shuffled"] >= 0.75),
        "S4_label_identity": abs(ss["excess_label_shuffled"]
                                 - ss["excess_unshuffled"]) <= 1e-9,
        "S5_common_truth_control_cross_run_survives":
            ct["excess_cross_run_shuffled"] > 0.80,
    }
    return {"seed_specific": ss, "common_truth_control": ct, "claims": claims}


def main():
    result = {}
    for label, seeds in [("primary", PRIMARY), ("robustness", ROBUST)]:
        r = run_set(seeds)
        result[label] = r
        ss, ct = r["seed_specific"], r["common_truth_control"]
        print(label, "seed-specific excess unshuffled",
              round(ss["excess_unshuffled"], 3),
              "alignment", round(ss["excess_alignment_shuffled"], 3),
              "cross-run", round(ss["excess_cross_run_shuffled"], 3),
              "| common-truth cross-run",
              round(ct["excess_cross_run_shuffled"], 3), r["claims"])
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(result, f, indent=1, default=float)
    print("wrote results.json")


if __name__ == "__main__":
    main()
