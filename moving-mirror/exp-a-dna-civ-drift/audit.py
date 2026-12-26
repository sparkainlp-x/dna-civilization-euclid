# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment A: moving-mirror self-tracking anchor under drifting
meaning-homes. Implements prereg.md exactly (frozen before this code).
Classical toy simulation ONLY; metaphors only; no claim about nature,
quantum mechanics, brains, consciousness, or genetics. Local only.
"""
import hashlib
import json
import os

import numpy as np

# --- Frozen parameters (prereg.md) ---
K, D, N, T = 6, 8, 64, 200
ALPHA, BETA = 0.20, 0.05
MUT_SD, INIT_SD = 0.05, 0.3
DRIFT_SD = 0.02
REPORT_SD, LAG, GAMMA = 0.02, 3, 0.20
G_CAL = (ALPHA + BETA) / BETA          # 5.0
G_WRONG = 10.0
CLIP = 0.25
PRIMARY_SEEDS = list(range(41001, 41129))     # 41001..41128
ROBUST_SEEDS = list(range(42001, 42129))      # 42001..42128

DRIFT_ARMS = ["static", "tracked", "oracle", "single", "danger"]
NODRIFT_ARMS = ["static0", "tracked0"]


def infer_home(anchor_then, report, gain):
    """Calibrated mirror inversion: h_hat = a + G * (r - a)."""
    return anchor_then + gain * (report - anchor_then)


def clipped_step(step, clip=CLIP):
    return np.clip(step, -clip, clip)


def pairwise_mean_dist(P):
    """Mean pairwise Euclidean distance between rows of P (K, d)."""
    dists = [np.linalg.norm(P[i] - P[j])
             for i in range(len(P)) for j in range(i + 1, len(P))]
    return float(np.mean(dists))


def assignment_accuracy(X, H):
    """X (N,K,d), H (K,d): fraction of copies nearest their own home."""
    # dist[n,k,j] = ||X[n,k] - H[j]||
    dist = np.linalg.norm(X[:, :, None, :] - H[None, None, :, :], axis=3)
    nearest = np.argmin(dist, axis=2)              # (N,K)
    return float(np.mean(nearest == np.arange(X.shape[1])[None, :]))


def arm_metrics(X, H):
    """X (N,K,d) agent copies, H (K,d) true homes at final step."""
    mse = float(np.mean((X - H[None]) ** 2))
    centroids = X.mean(axis=0)
    div_ratio = pairwise_mean_dist(centroids) / pairwise_mean_dist(H)
    return {"mse": mse, "diversity_ratio": float(div_ratio),
            "assignment": assignment_accuracy(X, H)}


def _run_condition(arm_names, H0, X0, drift_steps, mutation, report_noise,
                   drifting):
    """Run one condition (drifting True/False) for all its arms paired
    on the same pre-generated streams. Returns {arm: metrics} plus
    clip-binding fractions for mirror arms."""
    A = len(arm_names)
    H = H0.copy()
    X = np.repeat(X0[None], A, axis=0)                       # (A,N,K,d)
    anchor = np.repeat(H0[None], A, axis=0)                  # (A,K,d)
    for i, name in enumerate(arm_names):
        if name == "single":
            anchor[i] = H0.mean(axis=0, keepdims=True)
    # histories for lagged mirror reports: index = time 0..T
    report_hist = np.zeros((A, T + 1, K, D))
    anchor_hist = np.zeros((A, T + 1, K, D))
    report_hist[:, 0] = X.mean(axis=1) + report_noise[0][None]
    anchor_hist[:, 0] = anchor
    clip_hits = {name: 0 for name in arm_names}
    clip_total = {name: 0 for name in arm_names}
    gain = {"tracked": G_CAL, "tracked0": G_CAL, "danger": G_WRONG}

    for t in range(1, T + 1):
        if drifting:
            H = H + drift_steps[t - 1]
        X = (X + mutation[t - 1][None]
             + ALPHA * (anchor[:, None] - X)
             + BETA * (H[None, None] - X))
        report_hist[:, t] = X.mean(axis=1) + report_noise[t][None]
        for i, name in enumerate(arm_names):
            if name in gain and t >= LAG:
                h_hat = infer_home(anchor_hist[i, t - LAG],
                                   report_hist[i, t - LAG], gain[name])
                step = GAMMA * (h_hat - anchor[i])
                clip_hits[name] += int(np.sum(np.abs(step) > CLIP))
                clip_total[name] += step.size
                anchor[i] = anchor[i] + clipped_step(step)
            elif name == "oracle":
                anchor[i] = H
            # static / single / static0: anchor unchanged
        anchor_hist[:, t] = anchor

    out = {}
    for i, name in enumerate(arm_names):
        out[name] = arm_metrics(X[i], H)
        if name in gain:
            out[name]["clip_frac"] = (clip_hits[name] / clip_total[name]
                                      if clip_total[name] else 0.0)
    return out


def simulate_seed(seed):
    """One replicate: drift + no-drift conditions, paired streams."""
    rng = np.random.default_rng(seed)
    H0 = rng.normal(size=(K, D))
    X0 = H0[None] + rng.normal(scale=INIT_SD, size=(N, K, D))
    drift_steps = rng.normal(scale=DRIFT_SD, size=(T, K, D))
    mutation = rng.normal(scale=MUT_SD, size=(T, N, K, D))
    report_noise = rng.normal(scale=REPORT_SD, size=(T + 1, K, D))
    out = {}
    out.update(_run_condition(DRIFT_ARMS, H0, X0, drift_steps, mutation,
                              report_noise, drifting=True))
    out.update(_run_condition(NODRIFT_ARMS, H0, X0, drift_steps, mutation,
                              report_noise, drifting=False))
    return out


def aggregate(seeds):
    """Mean over seeds of per-seed metrics (+ sd of MSE, exploratory)."""
    per_seed = [simulate_seed(s) for s in seeds]
    arms = DRIFT_ARMS + NODRIFT_ARMS
    agg = {}
    for arm in arms:
        agg[arm] = {}
        for metric in ("mse", "diversity_ratio", "assignment"):
            vals = np.array([r[arm][metric] for r in per_seed])
            agg[arm][metric] = float(vals.mean())
            agg[arm][metric + "_sd"] = float(vals.std(ddof=1))
        if "clip_frac" in per_seed[0][arm]:
            agg[arm]["clip_frac"] = float(
                np.mean([r[arm]["clip_frac"] for r in per_seed]))
    return agg


def evaluate_claims(agg):
    """Frozen bars C1..C9 from prereg.md. Returns {claim: {...}}."""
    m = {arm: agg[arm]["mse"] for arm in agg}
    div = {arm: agg[arm]["diversity_ratio"] for arm in agg}
    asg = {arm: agg[arm]["assignment"] for arm in agg}
    claims = {
        "C1_tracked_beats_static": {
            "value": m["tracked"] / m["static"], "bar": "<= 0.35",
            "pass": bool(m["tracked"] <= 0.35 * m["static"])},
        "C2_tracked_near_oracle": {
            "value": m["tracked"] / m["oracle"], "bar": "<= 2.00",
            "pass": bool(m["tracked"] <= 2.00 * m["oracle"])},
        "C3_drift_bites_static": {
            "value": m["static"] / m["oracle"], "bar": ">= 3.00",
            "pass": bool(m["static"] >= 3.00 * m["oracle"])},
        "C4_no_harm_no_drift": {
            "value": m["tracked0"] / m["static0"], "bar": "<= 1.35",
            "pass": bool(m["tracked0"] <= 1.35 * m["static0"])},
        "C5_tracked_diversity": {
            "value": div["tracked"], "bar": ">= 0.70",
            "pass": bool(div["tracked"] >= 0.70)},
        "C6_single_diversity_collapse": {
            "value": div["single"], "bar": "<= 0.40",
            "pass": bool(div["single"] <= 0.40)},
        "C7_tracked_assignment": {
            "value": asg["tracked"], "bar": ">= 0.90",
            "pass": bool(asg["tracked"] >= 0.90)},
        "C8_single_assignment_damage": {
            "value": asg["tracked"] - asg["single"], "bar": ">= 0.15",
            "pass": bool(asg["single"] <= asg["tracked"] - 0.15)},
        "C9_wrong_calibration_hurts": {
            "value": m["danger"] / m["tracked"], "bar": ">= 1.20",
            "pass": bool(m["danger"] >= 1.20 * m["tracked"])},
    }
    return claims


def run_all():
    out = {"experiment": "exp-a-dna-civ-drift",
           "limits": ("classical toy simulation only; metaphors only; "
                      "no nature/quantum/brain/consciousness/genetics "
                      "claim; zero external replication; local only"),
           "params": {"K": K, "d": D, "N": N, "T": T, "alpha": ALPHA,
                      "beta": BETA, "mut_sd": MUT_SD, "init_sd": INIT_SD,
                      "drift_sd": DRIFT_SD, "report_sd": REPORT_SD,
                      "lag": LAG, "gamma": GAMMA, "G_cal": G_CAL,
                      "G_wrong": G_WRONG, "clip": CLIP},
           "sets": {}}
    for label, seeds in (("primary", PRIMARY_SEEDS),
                         ("robustness", ROBUST_SEEDS)):
        agg = aggregate(seeds)
        claims = evaluate_claims(agg)
        out["sets"][label] = {
            "seeds": [seeds[0], seeds[-1]], "n_seeds": len(seeds),
            "arms": agg, "claims": claims,
            "score": int(sum(c["pass"] for c in claims.values())),
            "n_claims": len(claims)}
    return out


def write_results_md(out, path):
    here = os.path.dirname(os.path.abspath(__file__))
    prereg_hash = ""
    ppath = os.path.join(here, "prereg.md")
    if os.path.exists(ppath):
        with open(ppath, "rb") as f:
            prereg_hash = hashlib.sha256(f.read()).hexdigest()
    lines = []
    lines.append("<!-- SPDX-License-Identifier: AGPL-3.0-only -->")
    lines.append("<!-- Copyright (c) 2026 Jean-Francois Brisson "
                 "(Spark AI NLP) -->")
    lines.append("# Results — Experiment A: moving-mirror self-tracking "
                 "anchor under drifting meaning-homes")
    lines.append("")
    lines.append("Classical toy simulation ONLY; metaphors only; no "
                 "nature/quantum/brain/consciousness/genetics claim. "
                 "Zero external replication. Local only, nothing pushed.")
    lines.append(f"Preregistration frozen before code: `prereg.md` "
                 f"sha256 `{prereg_hash}`. Bars never moved; FAILs kept.")
    lines.append("")
    for label in ("primary", "robustness"):
        s = out["sets"][label]
        lines.append(f"## {label.capitalize()} set — seeds "
                     f"{s['seeds'][0]}..{s['seeds'][1]} "
                     f"({s['n_seeds']} replicates): "
                     f"score {s['score']}/{s['n_claims']}")
        lines.append("")
        lines.append("| arm | MSE | diversity ratio | assignment |")
        lines.append("|---|---|---|---|")
        for arm in DRIFT_ARMS + NODRIFT_ARMS:
            a = s["arms"][arm]
            lines.append(f"| {arm} | {a['mse']:.6f} | "
                         f"{a['diversity_ratio']:.4f} | "
                         f"{a['assignment']:.4f} |")
        lines.append("")
        lines.append("| claim | value | bar | verdict |")
        lines.append("|---|---|---|---|")
        for name, c in s["claims"].items():
            lines.append(f"| {name} | {c['value']:.4f} | {c['bar']} | "
                         f"{'PASS' if c['pass'] else 'FAIL'} |")
        lines.append("")
        fails = [n for n, c in s["claims"].items() if not c["pass"]]
        lines.append("FAILs kept: " + (", ".join(fails) if fails else "none"))
        lines.append("")
    lines.append("## Exploratory (no claims, no bars)")
    lines.append("")
    for label in ("primary", "robustness"):
        s = out["sets"][label]
        lines.append(f"- {label}: clip-binding fraction tracked "
                     f"{s['arms']['tracked'].get('clip_frac', 0):.6f}, "
                     f"danger {s['arms']['danger'].get('clip_frac', 0):.6f}, "
                     f"tracked0 {s['arms']['tracked0'].get('clip_frac', 0):.6f}; "
                     f"per-seed MSE sd tracked {s['arms']['tracked']['mse_sd']:.6f}, "
                     f"static {s['arms']['static']['mse_sd']:.6f}, "
                     f"danger {s['arms']['danger']['mse_sd']:.6f}.")
    lines.append("")
    lines.append("Anything noticed in the exploratory lines is a "
                 "hypothesis for a future preregistration, not a result "
                 "of this one. No post-hoc claim upgrades.")
    lines.append("")
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    results = run_all()
    with open(os.path.join(here, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    write_results_md(results, os.path.join(here, "results.md"))
    for label in ("primary", "robustness"):
        s = results["sets"][label]
        print(f"{label}: score {s['score']}/{s['n_claims']}")
        for arm in DRIFT_ARMS + NODRIFT_ARMS:
            a = s["arms"][arm]
            print(f"  {arm:9s} mse={a['mse']:.6f} "
                  f"div={a['diversity_ratio']:.4f} "
                  f"asg={a['assignment']:.4f}")
        for name, c in s["claims"].items():
            print(f"  {name}: value={c['value']:.4f} bar {c['bar']} "
                  f"{'PASS' if c['pass'] else 'FAIL'}")
