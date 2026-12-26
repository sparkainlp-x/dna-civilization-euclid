# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment A3: timid-mirror danger (drift-rate under-calibration)
for the A2 gated damped tracked anchor under drifting meaning-homes. Implements prereg.md exactly (frozen
before this code; sha256 in prereg.sha256). Classical toy simulation
ONLY; metaphors only; no claim about nature, quantum mechanics, brains,
consciousness, or genetics. Local only, nothing pushed.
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
REPORT_SD, LAG, CLIP = 0.02, 3, 0.25
# New mirror
BETA_HAT = BETA                 # calibrated tracked arm
BETA_HAT_BETADANGER = BETA / 4.0  # retired beta axis (exploratory)
Q_HOME = DRIFT_SD ** 2          # assumed home random-walk var/step
Q_HAT_DANGER = Q_HOME / 16.0    # assumed drift sd 0.005 vs true 0.02
W_CENT = MUT_SD ** 2 / N        # centroid mutation-mean var/step
R_REPORT = REPORT_SD ** 2
P0_CENT = INIT_SD ** 2 / N      # initial centroid variance
RHO_V = 0.90                    # velocity EMA damping
LAMBDA_V = 0.50                 # velocity extrapolation damping
GATE_MSQ = 0.010                # drift-gate latch threshold (disp msq)
# Legacy exp-a mirror (exploratory comparator)
LEGACY_GAMMA = 0.20
LEGACY_G = (ALPHA + BETA) / BETA    # 5.0

PRIMARY_SEEDS = list(range(61001, 61129))     # 61001..61128
ROBUST_SEEDS = list(range(62001, 62129))      # 62001..62128

DRIFT_ARMS = ["static", "tracked", "oracle", "single", "danger",
              "betadanger", "legacy", "ungated", "novel"]
NODRIFT_ARMS = ["static0", "tracked0", "ungated0", "legacy0"]
# New-mirror arms: name -> (beta_hat, q_hat, lambda_v, gate_forced_open)
MIRROR = {
    "tracked": (BETA_HAT, Q_HOME, LAMBDA_V, False),
    "danger": (BETA_HAT, Q_HAT_DANGER, LAMBDA_V, False),
    "betadanger": (BETA_HAT_BETADANGER, Q_HOME, LAMBDA_V, False),
    "ungated": (BETA_HAT, Q_HOME, LAMBDA_V, True),
    "novel": (BETA_HAT, Q_HOME, 0.0, False),
    "tracked0": (BETA_HAT, Q_HOME, LAMBDA_V, False),
    "ungated0": (BETA_HAT, Q_HOME, LAMBDA_V, True),
}
LEGACY_ARMS = {"legacy", "legacy0"}


def clipped_step(step, clip=CLIP):
    return np.clip(step, -clip, clip)


def filter_matrices(beta_hat, q_hat=Q_HOME):
    """Transition F and process-noise Q for state [home, centroid]."""
    F = np.array([[1.0, 0.0],
                  [beta_hat, 1.0 - ALPHA - beta_hat]])
    Q = np.array([[q_hat, beta_hat * q_hat],
                  [beta_hat * q_hat,
                   beta_hat ** 2 * q_hat + W_CENT]])
    return F, Q


def kalman_cov_step(P, beta_hat, do_predict, q_hat=Q_HOME):
    """One covariance predict (optional) + report-update step.
    Returns (gain[2], P_new). Deterministic given beta_hat."""
    if do_predict:
        F, Q = filter_matrices(beta_hat, q_hat)
        P = F @ P @ F.T + Q
    S = P[1, 1] + R_REPORT
    gain = np.array([P[0, 1], P[1, 1]]) / S
    P_new = P - np.outer(gain, P[1, :])
    P_new = 0.5 * (P_new + P_new.T)
    return gain, P_new


def gate_disp_msq(h_hat, H0):
    """Per-symbol mean squared estimated displacement from H0."""
    return np.mean((h_hat - H0) ** 2, axis=1)          # (K,)


def target_anchor(h_hat, v, lambda_v):
    """Damped velocity extrapolation over the report lag."""
    return h_hat + lambda_v * LAG * v


def pairwise_mean_dist(P):
    dists = [np.linalg.norm(P[i] - P[j])
             for i in range(len(P)) for j in range(i + 1, len(P))]
    return float(np.mean(dists))


def assignment_accuracy(X, H):
    dist = np.linalg.norm(X[:, :, None, :] - H[None, None, :, :], axis=3)
    nearest = np.argmin(dist, axis=2)              # (N,K)
    return float(np.mean(nearest == np.arange(X.shape[1])[None, :]))


def arm_metrics(X, H):
    mse = float(np.mean((X - H[None]) ** 2))
    centroids = X.mean(axis=0)
    div_ratio = pairwise_mean_dist(centroids) / pairwise_mean_dist(H)
    return {"mse": mse, "diversity_ratio": float(div_ratio),
            "assignment": assignment_accuracy(X, H)}


class MirrorState:
    """Damped estimator + latched drift gate + damped velocity."""

    def __init__(self, H0, beta_hat, q_hat, lambda_v, forced_open):
        self.beta_hat = beta_hat
        self.q_hat = q_hat
        self.lambda_v = lambda_v
        self.h_hat = H0.copy()
        self.c_hat = H0.copy()
        self.prev_h = H0.copy()
        self.v = np.zeros_like(H0)
        self.P = np.diag([0.0, P0_CENT])
        self.gate_open = np.full(K, bool(forced_open))
        self.gate_open_time = np.full(K, np.nan)
        if forced_open:
            self.gate_open_time[:] = 0.0
        self.clip_hits = 0
        self.clip_total = 0

    def update(self, t, s, report_s, anchor_hist):
        """Process lagged report r_s at wall time t; return new anchor
        or None if the gate is closed for every symbol (anchor then
        stays exactly where it was, per symbol)."""
        if s == 0:
            c_pred = self.c_hat
            gain, self.P = kalman_cov_step(self.P, self.beta_hat,
                                           do_predict=False,
                                           q_hat=self.q_hat)
        else:
            b = self.beta_hat
            c_pred = (b * self.h_hat
                      + (1.0 - ALPHA - b) * self.c_hat
                      + ALPHA * anchor_hist[s - 1])
            gain, self.P = kalman_cov_step(self.P, self.beta_hat,
                                           do_predict=True,
                                           q_hat=self.q_hat)
        innov = report_s - c_pred
        self.h_hat = self.h_hat + gain[0] * innov
        self.c_hat = c_pred + gain[1] * innov
        if s >= 1:
            self.v = (RHO_V * self.v
                      + (1.0 - RHO_V) * (self.h_hat - self.prev_h))
        self.prev_h = self.h_hat.copy()
        return gain


def _run_condition(arm_names, H0, X0, drift_steps, mutation,
                   report_noise, drifting):
    A = len(arm_names)
    H = H0.copy()
    X = np.repeat(X0[None], A, axis=0)                       # (A,N,K,d)
    anchor = np.repeat(H0[None], A, axis=0)                  # (A,K,d)
    for i, name in enumerate(arm_names):
        if name == "single":
            anchor[i] = H0.mean(axis=0, keepdims=True)
    report_hist = np.zeros((A, T + 1, K, D))
    anchor_hist = np.zeros((A, T + 1, K, D))
    report_hist[:, 0] = X.mean(axis=1) + report_noise[0][None]
    anchor_hist[:, 0] = anchor
    mirrors = {}
    legacy_clip = {}
    for i, name in enumerate(arm_names):
        if name in MIRROR:
            b, qh, lam, forced = MIRROR[name]
            mirrors[i] = MirrorState(H0, b, qh, lam, forced)
        if name in LEGACY_ARMS:
            legacy_clip[i] = [0, 0]        # hits, total

    for t in range(1, T + 1):
        if drifting:
            H = H + drift_steps[t - 1]
        X = (X + mutation[t - 1][None]
             + ALPHA * (anchor[:, None] - X)
             + BETA * (H[None, None] - X))
        report_hist[:, t] = X.mean(axis=1) + report_noise[t][None]
        for i, name in enumerate(arm_names):
            if i in mirrors and t >= LAG:
                s = t - LAG
                ms = mirrors[i]
                ms.update(t, s, report_hist[i, s], anchor_hist[i])
                disp = gate_disp_msq(ms.h_hat, H0)
                newly = (~ms.gate_open) & (disp >= GATE_MSQ)
                ms.gate_open_time[newly] = float(t)
                ms.gate_open = ms.gate_open | newly
                if np.any(ms.gate_open):
                    target = target_anchor(ms.h_hat, ms.v, ms.lambda_v)
                    step = target - anchor[i]
                    open_dims = np.repeat(ms.gate_open[:, None], D, axis=1)
                    ms.clip_hits += int(np.sum(
                        (np.abs(step) > CLIP) & open_dims))
                    ms.clip_total += int(np.sum(open_dims))
                    anchor[i] = np.where(
                        open_dims, anchor[i] + clipped_step(step),
                        anchor[i])
            elif name in LEGACY_ARMS and t >= LAG:
                s = t - LAG
                h_hat = (anchor_hist[i, s]
                         + LEGACY_G * (report_hist[i, s]
                                       - anchor_hist[i, s]))
                step = LEGACY_GAMMA * (h_hat - anchor[i])
                legacy_clip[i][0] += int(np.sum(np.abs(step) > CLIP))
                legacy_clip[i][1] += step.size
                anchor[i] = anchor[i] + clipped_step(step)
            elif name == "oracle":
                anchor[i] = H
            # static / single / static0: anchor unchanged
        anchor_hist[:, t] = anchor

    out = {}
    for i, name in enumerate(arm_names):
        out[name] = arm_metrics(X[i], H)
        if name in MIRROR:
            ms = mirrors[i]
            out[name]["clip_frac"] = (ms.clip_hits / ms.clip_total
                                      if ms.clip_total else 0.0)
            out[name]["gate_open_frac"] = float(np.mean(ms.gate_open))
            opened = ms.gate_open_time[~np.isnan(ms.gate_open_time)]
            out[name]["gate_open_time"] = (float(np.mean(opened))
                                           if opened.size else float("nan"))
        if name in LEGACY_ARMS:
            hits, total = legacy_clip[i]
            out[name]["clip_frac"] = hits / total if total else 0.0
    return out


def simulate_seed(seed):
    """One replicate: drift + no-drift conditions, paired streams.
    Stream layout identical to exp-a."""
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
    per_seed = [simulate_seed(s) for s in seeds]
    agg = {}
    for arm in DRIFT_ARMS + NODRIFT_ARMS:
        agg[arm] = {}
        for metric in ("mse", "diversity_ratio", "assignment"):
            vals = np.array([r[arm][metric] for r in per_seed])
            agg[arm][metric] = float(vals.mean())
            agg[arm][metric + "_sd"] = float(vals.std(ddof=1))
        for metric in ("clip_frac", "gate_open_frac", "gate_open_time"):
            if metric in per_seed[0][arm]:
                vals = np.array([r[arm][metric] for r in per_seed],
                                dtype=float)
                agg[arm][metric] = (float(np.nanmean(vals))
                                    if np.any(~np.isnan(vals)) else None)
    return agg


def evaluate_claims(agg):
    """Frozen bars C1..C12 from prereg.md."""
    m = {arm: agg[arm]["mse"] for arm in agg}
    div = {arm: agg[arm]["diversity_ratio"] for arm in agg}
    asg = {arm: agg[arm]["assignment"] for arm in agg}
    claims = {
        "C1_tracked_beats_static": {
            "value": m["tracked"] / m["static"], "bar": "<= 0.30",
            "pass": bool(m["tracked"] <= 0.30 * m["static"])},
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
            "value": div["tracked"], "bar": ">= 0.90",
            "pass": bool(div["tracked"] >= 0.90)},
        "C6_single_diversity_collapse": {
            "value": div["single"], "bar": "<= 0.40",
            "pass": bool(div["single"] <= 0.40)},
        "C7_tracked_assignment": {
            "value": asg["tracked"], "bar": ">= 0.95",
            "pass": bool(asg["tracked"] >= 0.95)},
        "C8_single_assignment_damage": {
            "value": asg["tracked"] - asg["single"], "bar": ">= 0.15",
            "pass": bool(asg["single"] <= asg["tracked"] - 0.15)},
        "C9_timid_mirror_danger_q16": {
            "value": m["danger"] / m["tracked"], "bar": ">= 1.20",
            "pass": bool(m["danger"] >= 1.20 * m["tracked"])},
        "C10_clip_tax_addressed": {
            "value": agg["tracked"]["clip_frac"], "bar": "<= 0.01",
            "pass": bool(agg["tracked"]["clip_frac"] <= 0.01)},
        "C11_gate_opens_under_drift": {
            "value": agg["tracked"]["gate_open_frac"], "bar": ">= 0.90",
            "pass": bool(agg["tracked"]["gate_open_frac"] >= 0.90)},
        "C12_gate_abstains_no_drift": {
            "value": agg["tracked0"]["gate_open_frac"], "bar": "<= 0.05",
            "pass": bool(agg["tracked0"]["gate_open_frac"] <= 0.05)},
    }
    return claims


def run_all():
    out = {"experiment": "exp-a3-timid-mirror-danger",
           "limits": ("classical toy simulation only; metaphors only; "
                      "no nature/quantum/brain/consciousness/genetics "
                      "claim; zero external replication; local only"),
           "params": {"K": K, "d": D, "N": N, "T": T, "alpha": ALPHA,
                      "beta": BETA, "mut_sd": MUT_SD, "init_sd": INIT_SD,
                      "drift_sd": DRIFT_SD, "report_sd": REPORT_SD,
                      "lag": LAG, "clip": CLIP, "beta_hat": BETA_HAT,
                      "q_hat_danger": Q_HAT_DANGER,
                      "beta_hat_betadanger": BETA_HAT_BETADANGER,
                      "rho_v": RHO_V, "lambda_v": LAMBDA_V,
                      "gate_msq": GATE_MSQ},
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
    lines.append("# Results — Experiment A3: timid-mirror danger "
                 "(drift-rate under-calibration)")
    lines.append("")
    lines.append("Classical toy simulation ONLY; metaphors only; no "
                 "nature/quantum/brain/consciousness/genetics claim. "
                 "Zero external replication. Local only, nothing pushed.")
    lines.append(f"Preregistration frozen before code: `prereg.md` "
                 f"sha256 `{prereg_hash}`. Bars never moved; FAILs kept. "
                 "Beta-axis danger retired per A2 K3 (see prereg); "
                 "C9 tests drift-rate under-calibration q_hat=q/16.")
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
        a = s["arms"]
        lines.append(
            f"- {label}: legacy MSE {a['legacy']['mse']:.6f} "
            f"(clip {a['legacy']['clip_frac']:.4f}), legacy0 MSE "
            f"{a['legacy0']['mse']:.6f} (clip "
            f"{a['legacy0']['clip_frac']:.4f}); ungated MSE "
            f"{a['ungated']['mse']:.6f}, ungated0/static0 "
            f"{a['ungated0']['mse'] / a['static0']['mse']:.4f}; "
            f"novel (no velocity) MSE {a['novel']['mse']:.6f} vs "
            f"tracked {a['tracked']['mse']:.6f}; danger clip "
            f"{a['danger']['clip_frac']:.4f}, danger gate-open "
            f"{a['danger']['gate_open_frac']:.4f}; tracked gate-open "
            f"{a['tracked']['gate_open_frac']:.4f} mean opening t "
            f"{a['tracked']['gate_open_time']:.1f}, tracked0 gate-open "
            f"{a['tracked0']['gate_open_frac']:.4f}; per-seed MSE sd "
            f"tracked {a['tracked']['mse_sd']:.6f}, static "
            f"{a['static']['mse_sd']:.6f}, danger "
            f"{a['danger']['mse_sd']:.6f}.")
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
            extra = ""
            if "clip_frac" in a:
                extra += f" clip={a['clip_frac']:.4f}"
            if "gate_open_frac" in a:
                extra += f" gate={a['gate_open_frac']:.4f}"
            print(f"  {arm:9s} mse={a['mse']:.6f} "
                  f"div={a['diversity_ratio']:.4f} "
                  f"asg={a['assignment']:.4f}{extra}")
        for name, c in s["claims"].items():
            print(f"  {name}: value={c['value']:.4f} bar {c['bar']} "
                  f"{'PASS' if c['pass'] else 'FAIL'}")
