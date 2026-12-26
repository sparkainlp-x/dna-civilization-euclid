# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment N2: stochastic-resonance sub-threshold drift gate vs
matched deterministic threshold lowering. Implements prereg.md exactly
(frozen before this code; sha256 in prereg.sha256). Classical toy
simulation ONLY; metaphors only; no nature/quantum/brain/
consciousness claim. Zero external replication."""
import hashlib
import json
import os

import numpy as np

K, D, N, T = 6, 8, 64, 200
ALPHA, BETA = 0.20, 0.05
MUT_SD, INIT_SD = 0.05, 0.3
DRIFT_SD = 0.02
REPORT_SD, LAG, CLIP = 0.02, 3, 0.25
Q_HOME = DRIFT_SD ** 2
W_CENT = MUT_SD ** 2 / N
R_REPORT = REPORT_SD ** 2
P0_CENT = INIT_SD ** 2 / N
RHO_V, LAMBDA_V = 0.90, 0.50
GATE_MSQ = 0.010
SMALL_DRIFT_SD = 0.008            # sub-threshold drift condition
MATCHED_GATE_MSQ = 0.005          # 0.010 - primary eta variance 0.005

PRIMARY_SEEDS = list(range(83001, 83129))
ROBUST_SEEDS = list(range(84001, 84129))


def gate_disp_msq(h_hat, H0, eta=None):
    """Per-symbol disp msq; eta (gate-statistic noise) added if given."""
    x = h_hat if eta is None else h_hat + eta
    return np.mean((x - H0) ** 2, axis=1)


# arm -> dict(kind, gate_threshold, gate_noise_var, sham_target_var,
#             forced_open). Mirror otherwise identical to A3 tracked.
def _mirror(gate_threshold=GATE_MSQ, gate_noise_var=0.0,
            sham_target_var=0.0, forced_open=False):
    return {"kind": "mirror", "gate_threshold": gate_threshold,
            "gate_noise_var": gate_noise_var,
            "sham_target_var": sham_target_var,
            "forced_open": forced_open, "r_hat": R_REPORT}


ARMS = {
    "static_s": {"kind": "static"},
    "oracle_s": {"kind": "oracle"},
    "tracked_s": _mirror(),
    "sr025": _mirror(gate_noise_var=0.0025),
    "sr05": _mirror(gate_noise_var=0.005),
    "sr10": _mirror(gate_noise_var=0.010),
    "matched_s": _mirror(gate_threshold=MATCHED_GATE_MSQ),
    "sham_s": _mirror(sham_target_var=0.005),
    "ungated_s": _mirror(forced_open=True),
    "static0": {"kind": "static"},
    "tracked0": _mirror(),
    "sr025_0": _mirror(gate_noise_var=0.0025),
    "sr05_0": _mirror(gate_noise_var=0.005),
    "sr10_0": _mirror(gate_noise_var=0.010),
    "matched0": _mirror(gate_threshold=MATCHED_GATE_MSQ),
    "sham0": _mirror(sham_target_var=0.005),
    "ungated0": _mirror(forced_open=True),
}
DRIFT_ARMS = ["static_s", "oracle_s", "tracked_s", "sr025", "sr05",
              "sr10", "matched_s", "sham_s", "ungated_s"]
NODRIFT_ARMS = ["static0", "tracked0", "sr025_0", "sr05_0", "sr10_0",
                "matched0", "sham0", "ungated0"]


def kalman_gains(r_hat_val, steps=T + 1):
    """Deterministic gain sequence gain[s] for s=0..T (A3 filter)."""
    F = np.array([[1.0, 0.0], [BETA, 1.0 - ALPHA - BETA]])
    Q = np.array([[Q_HOME, BETA * Q_HOME],
                  [BETA * Q_HOME, BETA ** 2 * Q_HOME + W_CENT]])
    P = np.diag([0.0, P0_CENT])
    gains = np.zeros((steps, 2))
    for s in range(steps):
        if s > 0:
            P = F @ P @ F.T + Q
        S = P[1, 1] + r_hat_val
        g = np.array([P[0, 1], P[1, 1]]) / S
        gains[s] = g
        P = P - np.outer(g, P[1, :])
        P = 0.5 * (P + P.T)
    return gains


_GAIN_CACHE = {}


def gains_for(r_hat_val):
    if r_hat_val not in _GAIN_CACHE:
        _GAIN_CACHE[r_hat_val] = kalman_gains(r_hat_val)
    return _GAIN_CACHE[r_hat_val]


def pairwise_mean_dist(P):
    dists = [np.linalg.norm(P[i] - P[j])
             for i in range(len(P)) for j in range(i + 1, len(P))]
    return float(np.mean(dists))


def assignment_accuracy(X, H):
    dist = np.linalg.norm(X[:, :, None, :] - H[None, None, :, :], axis=3)
    return float(np.mean(np.argmin(dist, axis=2)
                         == np.arange(X.shape[1])[None, :]))


def run_condition(arm_names, streams, drift_sd):
    H0, X0, drift_unit, mutation, report_noise, eta_unit = streams
    A = len(arm_names)
    H = H0.copy()
    X = np.repeat(X0[None], A, axis=0)                 # (A,N,K,D)
    anchor = np.repeat(H0[None], A, axis=0)            # (A,K,D)
    report_hist = np.zeros((A, T + 1, K, D))
    anchor_hist = np.zeros((A, T + 1, K, D))
    report_hist[:, 0] = X.mean(axis=1) + report_noise[0][None]
    anchor_hist[:, 0] = anchor
    # stacked mirror state
    midx = [i for i, n in enumerate(arm_names)
            if ARMS[n]["kind"] == "mirror"]
    M = len(midx)
    h_hat = np.repeat(H0[None], M, axis=0)
    c_hat = np.repeat(H0[None], M, axis=0)
    prev_h = h_hat.copy()
    vel = np.zeros_like(h_hat)
    gate_open = np.zeros((M, K), dtype=bool)
    gate_time = np.full((M, K), np.nan)
    for j, i in enumerate(midx):
        if ARMS[arm_names[i]]["forced_open"]:
            gate_open[j] = True
            gate_time[j] = 0.0
    clip_hits = np.zeros(M)
    clip_total = np.zeros(M)
    gain_seqs = [gains_for(ARMS[arm_names[i]]["r_hat"]) for i in midx]
    avg_mse = np.zeros(A)

    for t in range(1, T + 1):
        if drift_sd > 0:
            H = H + drift_sd * drift_unit[t - 1]
        X = (X + mutation[t - 1][None]
             + ALPHA * (anchor[:, None] - X)
             + BETA * (H[None, None] - X))
        avg_mse += np.mean((X - H[None, None]) ** 2, axis=(1, 2, 3))
        report_hist[:, t] = X.mean(axis=1) + report_noise[t][None]
        for i, name in enumerate(arm_names):
            if ARMS[name]["kind"] == "oracle":
                anchor[i] = H
        if t >= LAG and M:
            s = t - LAG
            for j, i in enumerate(midx):
                cfg = ARMS[arm_names[i]]
                rep = report_hist[i, s]
                if s == 0:
                    c_pred = c_hat[j]
                else:
                    c_pred = (BETA * h_hat[j]
                              + (1.0 - ALPHA - BETA) * c_hat[j]
                              + ALPHA * anchor_hist[i, s - 1])
                g = gain_seqs[j][s]
                innov = rep - c_pred
                h_hat[j] = h_hat[j] + g[0] * innov
                c_hat[j] = c_pred + g[1] * innov
                if s >= 1:
                    vel[j] = (RHO_V * vel[j]
                              + (1.0 - RHO_V) * (h_hat[j] - prev_h[j]))
                prev_h[j] = h_hat[j].copy()
                eta = (np.sqrt(cfg["gate_noise_var"]) * eta_unit[t]
                       if cfg["gate_noise_var"] > 0 else None)
                disp = gate_disp_msq(h_hat[j], H0, eta)
                newly = (~gate_open[j]) & (disp >= cfg["gate_threshold"])
                gate_time[j, newly] = float(t)
                gate_open[j] = gate_open[j] | newly
                if np.any(gate_open[j]):
                    target = h_hat[j] + LAMBDA_V * LAG * vel[j]
                    if cfg["sham_target_var"] > 0:
                        target = target + (np.sqrt(cfg["sham_target_var"])
                                           * eta_unit[t])
                    step = target - anchor[i]
                    open_dims = np.repeat(gate_open[j][:, None], D, axis=1)
                    clip_hits[j] += int(np.sum(
                        (np.abs(step) > CLIP) & open_dims))
                    clip_total[j] += int(np.sum(open_dims))
                    anchor[i] = np.where(
                        open_dims,
                        anchor[i] + np.clip(step, -CLIP, CLIP), anchor[i])
        anchor_hist[:, t] = anchor

    out = {}
    for i, name in enumerate(arm_names):
        mse = float(np.mean((X[i] - H[None]) ** 2))
        cent = X[i].mean(axis=0)
        rec = {"mse": mse, "avg_mse": float(avg_mse[i] / T),
               "diversity_ratio": float(pairwise_mean_dist(cent)
                                        / pairwise_mean_dist(H)),
               "assignment": assignment_accuracy(X[i], H)}
        if i in midx:
            j = midx.index(i)
            rec["h_mse"] = float(np.mean((h_hat[j] - H) ** 2))
            rec["gate_open_frac"] = float(np.mean(gate_open[j]))
            opened = gate_time[j][~np.isnan(gate_time[j])]
            rec["gate_open_time"] = (float(np.mean(opened))
                                     if opened.size else float("nan"))
            rec["clip_frac"] = (float(clip_hits[j] / clip_total[j])
                                if clip_total[j] else 0.0)
        out[name] = rec
    return out


def simulate_seed(seed):
    rng = np.random.default_rng(seed)
    H0 = rng.normal(size=(K, D))
    X0 = H0[None] + rng.normal(scale=INIT_SD, size=(N, K, D))
    drift_unit = rng.normal(size=(T, K, D))
    mutation = rng.normal(scale=MUT_SD, size=(T, N, K, D))
    report_noise = rng.normal(scale=REPORT_SD, size=(T + 1, K, D))
    eta_unit = rng.normal(size=(T + 1, K, D))
    streams = (H0, X0, drift_unit, mutation, report_noise, eta_unit)
    out = {}
    out.update(run_condition(DRIFT_ARMS, streams, SMALL_DRIFT_SD))
    out.update(run_condition(NODRIFT_ARMS, streams, 0.0))
    return out


def aggregate(seeds):
    per_seed = [simulate_seed(s) for s in seeds]
    agg = {}
    for arm in DRIFT_ARMS + NODRIFT_ARMS:
        agg[arm] = {}
        for metric in per_seed[0][arm]:
            vals = np.array([r[arm][metric] for r in per_seed],
                            dtype=float)
            agg[arm][metric] = (float(np.nanmean(vals))
                                if np.any(~np.isnan(vals)) else None)
            agg[arm][metric + "_sd"] = float(np.nanstd(vals, ddof=1))
    return agg


def evaluate_claims(agg):
    m = {a: agg[a]["avg_mse"] for a in agg}          # time-averaged MSE
    tax = lambda a: m[a] / m["static0"]
    ot = lambda a: agg[a]["gate_open_time"]
    def c(value, bar, ok):
        return {"value": float(value), "bar": bar, "pass": bool(ok)}
    return {
        "N2-1_drift_bites": c(m["static_s"] / m["oracle_s"], ">= 1.20",
                              m["static_s"] >= 1.20 * m["oracle_s"]),
        "N2-2_gate_delay_costs": c(m["tracked_s"] / m["ungated_s"],
                                   ">= 1.10",
                                   m["tracked_s"] >= 1.10 * m["ungated_s"]),
        "N2-3_sr_benefit": c(m["sr05"] / m["tracked_s"], "<= 0.95",
                             m["sr05"] <= 0.95 * m["tracked_s"]),
        "N2-4_sr_opens_sooner": c(ot("sr05") / ot("tracked_s"), "<= 0.50",
                                  ot("sr05") <= 0.50 * ot("tracked_s")),
        "N2-5_sr_dominates_matched": c(
            m["sr05"] / m["matched_s"],
            "<= 1.00 and tax_sr05 <= tax_matched+0.02",
            m["sr05"] <= m["matched_s"]
            and tax("sr05_0") <= tax("matched0") + 0.02),
        "N2-6_matched_benefit": c(m["matched_s"] / m["tracked_s"],
                                  "<= 0.97",
                                  m["matched_s"] <= 0.97 * m["tracked_s"]),
        "N2-7_sr_stationary_tax": c(tax("sr05_0"), "<= 1.05",
                                    tax("sr05_0") <= 1.05),
        "N2-8_matched_stationary_tax": c(tax("matched0"), "<= 1.05",
                                         tax("matched0") <= 1.05),
        "N2-9_sham_specificity": c(m["sham_s"] / m["sr05"], ">= 1.03",
                                   m["sham_s"] >= 1.03 * m["sr05"]),
        "N2-10_dose_trade": c(ot("sr10") / ot("sr025"),
                              "open10<=open05<=open025 and "
                              "tax10>=tax05>=tax025",
                              ot("sr10") <= ot("sr05") <= ot("sr025")
                              and tax("sr10_0") >= tax("sr05_0")
                              >= tax("sr025_0")),
    }


def run_all():
    out = {"experiment": "exp-n2-stochastic-resonance-gate",
           "limits": ("classical toy simulation only; metaphors only; "
                      "no nature/quantum/brain/consciousness claim; "
                      "zero external replication"),
           "params": {"K": K, "d": D, "N": N, "T": T, "alpha": ALPHA,
                      "beta": BETA, "small_drift_sd": SMALL_DRIFT_SD,
                      "mirror_q_assumed_sd": DRIFT_SD,
                      "report_sd": REPORT_SD, "lag": LAG, "clip": CLIP,
                      "gate_msq": GATE_MSQ,
                      "matched_gate_msq": MATCHED_GATE_MSQ,
                      "primary_eta_var": 0.005},
           "sets": {}}
    for label, seeds in (("primary", PRIMARY_SEEDS),
                         ("robustness", ROBUST_SEEDS)):
        agg = aggregate(seeds)
        claims = evaluate_claims(agg)
        out["sets"][label] = {
            "seeds": [seeds[0], seeds[-1]], "n_seeds": len(seeds),
            "arms": agg, "claims": claims,
            "score": int(sum(v["pass"] for v in claims.values())),
            "n_claims": len(claims)}
    return out


def _fmt(x, spec):
    return format(float("nan") if x is None else x, spec)


def write_results_md(out, path):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "prereg.md"), "rb") as f:
        prereg_hash = hashlib.sha256(f.read()).hexdigest()
    L = ["<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
         "<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->",
         "# Results — Experiment N2: stochastic-resonance drift gate "
         "vs matched threshold",
         "",
         "Classical toy simulation ONLY; metaphors only; no nature/quantum/"
         "brain/consciousness claim. Zero external replication.",
         f"Preregistration frozen before code: `prereg.md` sha256 "
         f"`{prereg_hash}`. Bars never moved; FAILs kept. Small drift sd "
         "0.008, primary metric time-averaged MSE t=1..200, SR eta var "
         "0.005 on gate statistic, matched gate threshold 0.005.",
         ""]
    for label in ("primary", "robustness"):
        s = out["sets"][label]
        a = s["arms"]
        L += [f"## {label.capitalize()} set — seeds {s['seeds'][0]}.."
              f"{s['seeds'][1]} ({s['n_seeds']} replicates): "
              f"score {s['score']}/{s['n_claims']}", "",
              "| arm | avgMSE | finalMSE | gate_open | open_time |",
              "|---|---|---|---|---|"]
        for arm in DRIFT_ARMS + NODRIFT_ARMS:
            r = a[arm]
            L.append(f"| {arm} | {r['avg_mse']:.6f} | {r['mse']:.6f} | "
                     f"{_fmt(r.get('gate_open_frac'), '.4f')} | "
                     f"{_fmt(r.get('gate_open_time'), '.1f')} |")
        L += ["", f"Stationary tax (avgMSE/static0): tracked0 "
              f"{a['tracked0']['avg_mse']/a['static0']['avg_mse']:.4f}, "
              f"sr025_0 {a['sr025_0']['avg_mse']/a['static0']['avg_mse']:.4f}, "
              f"sr05_0 {a['sr05_0']['avg_mse']/a['static0']['avg_mse']:.4f}, "
              f"sr10_0 {a['sr10_0']['avg_mse']/a['static0']['avg_mse']:.4f}, "
              f"matched0 {a['matched0']['avg_mse']/a['static0']['avg_mse']:.4f}, "
              f"ungated0 {a['ungated0']['avg_mse']/a['static0']['avg_mse']:.4f}.",
              "", "| claim | value | bar | verdict |",
              "|---|---|---|---|"]
        for name, cl in s["claims"].items():
            L.append(f"| {name} | {cl['value']:.4f} | {cl['bar']} | "
                     f"{'PASS' if cl['pass'] else 'FAIL'} |")
        fails = [n for n, cl in s["claims"].items() if not cl["pass"]]
        L += ["", "FAILs kept: " + (", ".join(fails) if fails else "none"),
              ""]
    L += ["## Exploratory (no claims, no bars)", ""]
    for label in ("primary", "robustness"):
        a = out["sets"][label]["arms"]
        L.append(
            f"- {label}: final-step MSE tracked_s {a['tracked_s']['mse']:.6f}, "
            f"sr05 {a['sr05']['mse']:.6f}, matched_s "
            f"{a['matched_s']['mse']:.6f}, static_s {a['static_s']['mse']:.6f}; "
            f"gate-open frac tracked_s {a['tracked_s']['gate_open_frac']:.4f}, "
            f"sr05 {a['sr05']['gate_open_frac']:.4f}, matched_s "
            f"{a['matched_s']['gate_open_frac']:.4f}, sr05_0 "
            f"{a['sr05_0']['gate_open_frac']:.4f}, matched0 "
            f"{a['matched0']['gate_open_frac']:.4f}; sham0 tax "
            f"{a['sham0']['avg_mse']/a['static0']['avg_mse']:.4f}; diversity "
            f"sr05 {a['sr05']['diversity_ratio']:.4f}, assignment "
            f"{a['sr05']['assignment']:.4f}.")
    L += ["", "Anything noticed in the exploratory lines is a hypothesis "
          "for a future preregistration, not a result of this one. "
          "No post-hoc claim upgrades.", ""]
    with open(path, "w") as f:
        f.write("\n".join(L))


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
            print(f"  {arm:12s} avgMSE={a['avg_mse']:.6f} "
                  f"final={a['mse']:.6f} "
                  f"gate={a.get('gate_open_frac', float('nan')):.4f} "
                  f"t_open={a.get('gate_open_time', float('nan')):.1f}")
        for name, cl in s["claims"].items():
            print(f"  {name}: {cl['value']:.4f} bar {cl['bar']} "
                  f"{'PASS' if cl['pass'] else 'FAIL'}")
