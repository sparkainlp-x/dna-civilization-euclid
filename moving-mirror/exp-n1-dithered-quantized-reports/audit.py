# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Experiment N1: dithered probes vs quantization deadband in the A3
gated damped tracked anchor. Implements prereg.md exactly (frozen
before this code; sha256 in prereg.sha256). Classical toy simulation
ONLY; metaphors only; no nature/quantum/brain/consciousness claim.
Zero external replication."""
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
DELTA = 0.12                      # quantization step, 6x report sd
DELTA_SMALL = 0.04                # exploratory boundary, 2x report sd

PRIMARY_SEEDS = list(range(81001, 81129))
ROBUST_SEEDS = list(range(82001, 82129))


def r_hat(delta):
    """Variance-calibrated assumed report variance for step delta."""
    return R_REPORT + delta ** 2 / 12.0


def quantize(x, delta=DELTA):
    return delta * np.round(x / delta)


def deliver_report(r, u, delta, w_frac, mode):
    """Report channel. r: raw report; u: paired Uniform(-1,1) probe.
    mode: clean | quant | subtract | sham | nonsub. w_frac: dither
    half-width as a fraction of delta."""
    if mode == "clean":
        return r
    if mode == "quant" or w_frac == 0.0:
        return quantize(r, delta)
    d = w_frac * delta * u
    if mode == "subtract":
        return quantize(r + d, delta) - d
    if mode == "nonsub":
        return quantize(r + d, delta)
    if mode == "sham":  # subtract wrong channel's probe (roll symbols)
        return quantize(r + d, delta) - np.roll(d, 1, axis=0)
    raise ValueError(mode)


# arm -> dict(kind, delta, w_frac, mode, r_hat)
def _mirror(delta, w_frac, mode):
    return {"kind": "mirror", "delta": delta, "w_frac": w_frac,
            "mode": mode,
            "r_hat": R_REPORT if mode == "clean" else r_hat(delta)}


ARMS = {
    "static": {"kind": "static"},
    "oracle": {"kind": "oracle"},
    "clean": _mirror(DELTA, 0.0, "clean"),
    "quant": _mirror(DELTA, 0.0, "quant"),
    "dither025": _mirror(DELTA, 0.25, "subtract"),
    "dither05": _mirror(DELTA, 0.50, "subtract"),
    "dither10": _mirror(DELTA, 1.00, "subtract"),
    "sham": _mirror(DELTA, 0.50, "sham"),
    "nonsub": _mirror(DELTA, 0.50, "nonsub"),
    "quant_d04": _mirror(DELTA_SMALL, 0.0, "quant"),
    "dither05_d04": _mirror(DELTA_SMALL, 0.50, "subtract"),
    "static0": {"kind": "static"},
    "quant0": _mirror(DELTA, 0.0, "quant"),
    "dither05_0": _mirror(DELTA, 0.50, "subtract"),
    "sham0": _mirror(DELTA, 0.50, "sham"),
}
DRIFT_ARMS = ["static", "oracle", "clean", "quant", "dither025",
              "dither05", "dither10", "sham", "nonsub", "quant_d04",
              "dither05_d04"]
NODRIFT_ARMS = ["static0", "quant0", "dither05_0", "sham0"]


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
    H0, X0, drift_unit, mutation, report_noise, dither_u = streams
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
                rep = deliver_report(report_hist[i, s], dither_u[s],
                                     cfg["delta"], cfg["w_frac"],
                                     cfg["mode"])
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
                disp = np.mean((h_hat[j] - H0) ** 2, axis=1)
                newly = (~gate_open[j]) & (disp >= GATE_MSQ)
                gate_time[j, newly] = float(t)
                gate_open[j] = gate_open[j] | newly
                if np.any(gate_open[j]):
                    target = h_hat[j] + LAMBDA_V * LAG * vel[j]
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
    dither_u = rng.uniform(-1.0, 1.0, size=(T + 1, K, D))
    streams = (H0, X0, drift_unit, mutation, report_noise, dither_u)
    out = {}
    out.update(run_condition(DRIFT_ARMS, streams, DRIFT_SD))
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
    m = {a: agg[a]["mse"] for a in agg}
    h = {a: agg[a].get("h_mse") for a in agg}
    def c(value, bar, ok):
        return {"value": float(value), "bar": bar, "pass": bool(ok)}
    return {
        "N1-1_quant_tax": c(m["quant"] / m["clean"], ">= 1.25",
                            m["quant"] >= 1.25 * m["clean"]),
        "N1-2_dither_benefit": c(m["dither05"] / m["quant"], "<= 0.90",
                                 m["dither05"] <= 0.90 * m["quant"]),
        "N1-3_partial_recovery": c(m["dither05"] / m["clean"], "<= 1.35",
                                   m["dither05"] <= 1.35 * m["clean"]),
        "N1-4_calibration_hmse": c(h["dither05"] / h["quant"], "<= 0.85",
                                   h["dither05"] <= 0.85 * h["quant"]),
        "N1-5_sham_specificity": c(m["sham"] / m["dither05"], ">= 1.05",
                                   m["sham"] >= 1.05 * m["dither05"]),
        "N1-6_dose": c(m["dither05"] / m["dither025"], "<= 1.00",
                       m["dither05"] <= m["dither025"]),
        "N1-7_overdose_plateau": c(m["dither10"] / m["dither05"],
                                   "<= 1.05",
                                   m["dither10"] <= 1.05 * m["dither05"]),
        "N1-8_stationary_tax": c(m["dither05_0"] / m["static0"], "<= 1.05",
                                 m["dither05_0"] <= 1.05 * m["static0"]),
        "N1-9_gate_abstains": c(agg["dither05_0"]["gate_open_frac"],
                                "<= 0.05",
                                agg["dither05_0"]["gate_open_frac"] <= 0.05),
        "N1-10_clip": c(agg["dither05"]["clip_frac"], "<= 0.01",
                        agg["dither05"]["clip_frac"] <= 0.01),
    }


def run_all():
    out = {"experiment": "exp-n1-dithered-quantized-reports",
           "limits": ("classical toy simulation only; metaphors only; "
                      "no nature/quantum/brain/consciousness claim; "
                      "zero external replication"),
           "params": {"K": K, "d": D, "N": N, "T": T, "alpha": ALPHA,
                      "beta": BETA, "drift_sd": DRIFT_SD,
                      "report_sd": REPORT_SD, "lag": LAG, "clip": CLIP,
                      "gate_msq": GATE_MSQ, "delta": DELTA,
                      "delta_small": DELTA_SMALL,
                      "r_hat_quant": r_hat(DELTA)},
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
         "# Results — Experiment N1: dithered probes vs quantization deadband",
         "",
         "Classical toy simulation ONLY; metaphors only; no nature/quantum/"
         "brain/consciousness claim. Zero external replication.",
         f"Preregistration frozen before code: `prereg.md` sha256 "
         f"`{prereg_hash}`. Bars never moved; FAILs kept. Delta=0.12 "
         "(6x report sd), subtractive known-probe dither, R_hat "
         "variance-calibrated for all quantized arms.",
         ""]
    for label in ("primary", "robustness"):
        s = out["sets"][label]
        L += [f"## {label.capitalize()} set — seeds {s['seeds'][0]}.."
              f"{s['seeds'][1]} ({s['n_seeds']} replicates): "
              f"score {s['score']}/{s['n_claims']}", "",
              "| arm | MSE | h_mse | gate_open | clip |",
              "|---|---|---|---|---|"]
        for arm in DRIFT_ARMS + NODRIFT_ARMS:
            a = s["arms"][arm]
            L.append(f"| {arm} | {a['mse']:.6f} | "
                     f"{_fmt(a.get('h_mse'), '.6f')} | "
                     f"{_fmt(a.get('gate_open_frac'), '.4f')} | "
                     f"{_fmt(a.get('clip_frac'), '.4f')} |")
        L += ["", "| claim | value | bar | verdict |",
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
            f"- {label}: nonsub MSE {a['nonsub']['mse']:.6f} "
            f"(nonsub/dither05 {a['nonsub']['mse']/a['dither05']['mse']:.3f}); "
            f"Delta=0.04 quant {a['quant_d04']['mse']:.6f} vs dither05_d04 "
            f"{a['dither05_d04']['mse']:.6f} "
            f"(ratio {a['dither05_d04']['mse']/a['quant_d04']['mse']:.3f}) "
            f"vs clean {a['clean']['mse']:.6f}; sham0/static0 "
            f"{a['sham0']['mse']/a['static0']['mse']:.4f}, "
            f"quant0/static0 {a['quant0']['mse']/a['static0']['mse']:.4f}, "
            f"dither05_0/static0 "
            f"{a['dither05_0']['mse']/a['static0']['mse']:.4f}; "
            f"gate-open times quant {a['quant']['gate_open_time']:.1f}, "
            f"dither05 {a['dither05']['gate_open_time']:.1f}; diversity "
            f"dither05 {a['dither05']['diversity_ratio']:.4f}, assignment "
            f"{a['dither05']['assignment']:.4f}.")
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
            print(f"  {arm:14s} mse={a['mse']:.6f} "
                  f"h_mse={a.get('h_mse', float('nan')):.6f} "
                  f"gate={a.get('gate_open_frac', float('nan')):.4f}")
        for name, cl in s["claims"].items():
            print(f"  {name}: {cl['value']:.4f} bar {cl['bar']} "
                  f"{'PASS' if cl['pass'] else 'FAIL'}")
