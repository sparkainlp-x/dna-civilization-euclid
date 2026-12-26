# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Exp B3: anticipation lead-time dose + heuristic lock-in cell.

Classical toy simulation ONLY; no claim about nature, brains, or
consciousness. See prereg.md (frozen, sha256 in prereg.sha256, before
this code was written).

Extends exp-B2: evidence-gated whole-phase anticipation ramp
(anticip_ramp, lead time matched to 1/eta=20 steps) vs the 8-step
timed ramp and full-time anticipation, corrected wrong control,
reversed rotation, and a confirmatory calibrator-alone cell
(kappa=0.05, T=180) with weight-concentration diagnostic. Replicates
vectorized with common random numbers pre-drawn per seed; all arms
exactly paired.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PRIMARY = list(range(51001, 51129))    # 128 fresh seeds
ROBUST = list(range(52001, 52129))     # 128 fresh seeds
BOOT_SEED = 20261229
N_AGENTS = 128
T_MAIN = 60
T_MAX = 180
PHASE = 20
SIGMA = 0.03
MIRROR_SEED_OFFSET = 999983
OBS_LAG = 2
OBS_NOISE = 0.10
OBS_EMA = 0.25
SELF_EMA = 0.08
MIRROR_GAMMA = 5.0
MIRROR_ETA = 0.05
KAPPA_MAIN = 0.01
HEALER_ALPHA = 0.05
REGISTER_THRESH = 0.30
ANTICIP_WINDOW_START = 12              # phase_step >= 12: last 8 steps

CONDS = {"baseline": (False, False, False),
         "observer": (True, False, False),
         "calibrator": (False, True, False),
         "healer": (False, False, True),
         "cal_heal": (False, True, True),
         "triad": (True, True, True)}
VARIANTS = ["original", "eta_matched", "mirror", "anticip_timed",
            "anticip_ramp", "anticip_full", "wrong_against"]
MIRROR_FAMILY = ("mirror", "anticip_timed", "anticip_ramp",
                 "anticip_full", "wrong_against")
REGIMES = ["nodrift", "drift", "drift_rev"]
# Targeted cells (disclosed cell selection from B2 sweep, see prereg)
CELL_RESCUE = {"kappa": 0.01, "horizon": 120,
               "variants": ["eta_matched", "anticip_ramp"]}
CELL_CAL = {"kappa": 0.05, "horizon": 180,
            "variants": ["original", "mirror", "anticip_ramp"]}


def bias_at(step, regime):
    """Channel bias vector at a step."""
    bias = np.zeros(3)
    if regime == "nodrift":
        bias[2] = 1.0
    elif regime == "drift":
        bias[[2, 0, 1][(step // PHASE) % 3]] = 1.0
    elif regime == "drift_rev":
        bias[[2, 1, 0][(step // PHASE) % 3]] = 1.0
    else:
        raise ValueError(regime)
    return bias


def mirror_target(est):
    """Target weights from estimated bias excess over channel median.

    est: (..., 3). Returns same shape, rows sum to 1.
    """
    excess = np.clip(est - np.median(est, axis=-1, keepdims=True), 0, None)
    t = np.exp(-MIRROR_GAMMA * excess)
    return t / t.sum(axis=-1, keepdims=True)


def register_seen(m, seen):
    """Register argmax channel as observed-corrupt if max(m) > thresh.

    m: (..., 3); seen: (..., 3) bool, updated in place and returned.
    """
    amax = np.argmax(m, axis=-1)
    strong = np.max(m, axis=-1) > REGISTER_THRESH
    idx = tuple(np.indices(amax.shape))
    seen[idx + (amax,)] |= strong
    return seen


def transform_target(target, variant, step, enabled):
    """Anticipation / wrong-control transform of the mirror target.

    target: (..., 3); enabled: (...) bool (evidence gate, anticip_timed
    only). Direction prior is +1 (drift rotation 2->0->1).
    """
    if variant == "mirror":
        return target
    if variant == "anticip_full":
        return np.roll(target, 1, axis=-1)
    if variant == "wrong_against":
        return np.roll(target, -1, axis=-1)
    if variant == "anticip_ramp":
        a = (step % PHASE) / (PHASE - 1)
        blended = (1.0 - a) * target + a * np.roll(target, 1, axis=-1)
        return np.where(enabled[..., None], blended, target)
    if variant == "anticip_timed":
        phase_step = step % PHASE
        if phase_step < ANTICIP_WINDOW_START:
            return target
        a = (phase_step - (ANTICIP_WINDOW_START - 1)) / \
            (PHASE - ANTICIP_WINDOW_START)
        blended = (1.0 - a) * target + a * np.roll(target, 1, axis=-1)
        return np.where(enabled[..., None], blended, target)
    raise ValueError(variant)


def make_noise(seeds, t_max=T_MAX):
    """Pre-draw common random numbers per seed (paired across arms)."""
    s = len(seeds)
    x0 = np.empty((s, N_AGENTS))
    read_noise = np.empty((t_max, s, N_AGENTS, 3))
    step_noise = np.empty((t_max, s, N_AGENTS))
    report_noise = np.empty((t_max, s, 3))
    for i, seed in enumerate(seeds):
        rng = np.random.default_rng(seed)
        x0[i] = rng.normal(1.0, 0.25, N_AGENTS)
        read_noise[:, i] = rng.normal(0, SIGMA, (t_max, N_AGENTS, 3))
        step_noise[:, i] = rng.normal(0, 0.001, (t_max, N_AGENTS))
        mrng = np.random.default_rng(seed + MIRROR_SEED_OFFSET)
        report_noise[:, i] = mrng.normal(0, OBS_NOISE, (t_max, 3))
    return {"x0": x0, "read": read_noise, "step": step_noise,
            "report": report_noise}


def simulate(noise, regime, variant, cond, kappa=KAPPA_MAIN,
             horizon=T_MAIN, return_w_conc=False):
    """Median |x| per replicate. cond = (observer, calibrator, healer)."""
    observer, calibrator, healer = cond
    s = noise["x0"].shape[0]
    x = noise["x0"].copy()
    w = np.full((s, N_AGENTS, 3), 1.0 / 3.0)
    healthy = np.array([0.5, 0.5, 0.0])
    m_global = np.zeros((s, 3))
    m_self = np.zeros((s, N_AGENTS, 3))
    seen_global = np.zeros((s, 3), dtype=bool)
    seen_self = np.zeros((s, N_AGENTS, 3), dtype=bool)
    biases = np.array([bias_at(t, regime) for t in range(horizon)])
    for step in range(horizon):
        readings = biases[step][None, None, :] + noise["read"][step]
        c = np.sum(w * readings, axis=2)
        if calibrator:
            if variant in MIRROR_FAMILY:
                if observer:
                    report = biases[max(0, step - OBS_LAG)][None, :] + \
                        noise["report"][step]
                    m_global = m_global + OBS_EMA * (report - m_global)
                    register_seen(m_global, seen_global)
                    enabled = np.broadcast_to(
                        (seen_global.sum(axis=1) >= 2)[:, None],
                        (s, N_AGENTS))
                    target = np.broadcast_to(
                        mirror_target(m_global)[:, None, :],
                        (s, N_AGENTS, 3))
                else:
                    m_self = m_self + SELF_EMA * (readings - m_self)
                    register_seen(m_self, seen_self)
                    enabled = seen_self.sum(axis=2) >= 2
                    target = mirror_target(m_self)
                target = transform_target(target, variant, step, enabled)
                w = w + MIRROR_ETA * (target - w)
            elif observer:
                eta = 0.05 if variant == "eta_matched" else 0.20
                w = w + eta * (healthy[None, None, :] - w)
            else:
                disagree = np.abs(readings - c[:, :, None])
                w = w * np.exp(-0.05 * disagree)
                w = w / w.sum(axis=2, keepdims=True)
            x = x - kappa * (x - c)
        if healer:
            x = x - HEALER_ALPHA * (x - c)
        x = x + noise["step"][step]
    errs = np.median(np.abs(x), axis=1)
    if return_w_conc:
        return errs, np.mean(np.max(w, axis=2), axis=1)
    return errs


def summarize(med):
    """Log-effects, excess, pair synergy, observer increment."""
    eff = {k: float(np.log(med["baseline"] / med[k])) for k in CONDS}
    singles = eff["observer"] + eff["calibrator"] + eff["healer"]
    return {
        "median_err": {k: float(v) for k, v in med.items()},
        "log_effects": eff,
        "sum_singles": float(singles),
        "excess": float(eff["triad"] - singles),
        "pair_synergy": float(eff["cal_heal"]
                              - (eff["calibrator"] + eff["healer"])),
        "observer_increment": float(eff["triad"] - eff["cal_heal"]),
    }


def run_set(seeds):
    noise = make_noise(seeds)
    errs = {}
    cache = {}   # conds without calibrator: variant/kappa independent

    def get(regime, variant, cond_name, kappa, horizon):
        key = (regime, variant, cond_name, kappa, horizon)
        if key in errs:
            return errs[key]
        cond = CONDS[cond_name]
        if not cond[1]:
            ckey = (regime, cond_name, horizon)
            if ckey not in cache:
                cache[ckey] = simulate(noise, regime, variant, cond,
                                       kappa, horizon)
            errs[key] = cache[ckey]
        else:
            errs[key] = simulate(noise, regime, variant, cond,
                                 kappa, horizon)
        return errs[key]

    # Main experiment
    main = {}
    for regime in REGIMES:
        main[regime] = {}
        for variant in VARIANTS:
            med = {c: float(np.median(get(regime, variant, c,
                                          KAPPA_MAIN, T_MAIN)))
                   for c in CONDS}
            main[regime][variant] = summarize(med)

    # Targeted cells (drift; disclosed selection from B2 sweep)
    cells = {}
    # Rescue cell T=120 kappa=0.01: triad effects
    cells["rescue_T120"] = {}
    for variant in CELL_RESCUE["variants"]:
        base = float(np.median(get("drift", variant, "baseline",
                                   CELL_RESCUE["kappa"],
                                   CELL_RESCUE["horizon"])))
        tri = float(np.median(get("drift", variant, "triad",
                                  CELL_RESCUE["kappa"],
                                  CELL_RESCUE["horizon"])))
        cells["rescue_T120"][variant] = {
            "median_err_baseline": base, "median_err_triad": tri,
            "triad_effect": float(np.log(base / tri))}
    # Cal-alone cell kappa=0.05 T=180 + weight concentration
    cells["cal_k0.05_T180"] = {}
    w_conc = {}
    for variant in CELL_CAL["variants"]:
        base = float(np.median(get("drift", variant, "baseline",
                                   CELL_CAL["kappa"],
                                   CELL_CAL["horizon"])))
        cal_errs, conc = simulate(noise, "drift", variant,
                                  CONDS["calibrator"],
                                  kappa=CELL_CAL["kappa"],
                                  horizon=CELL_CAL["horizon"],
                                  return_w_conc=True)
        errs[("drift", variant, "calibrator", CELL_CAL["kappa"],
              CELL_CAL["horizon"])] = cal_errs
        w_conc[variant] = conc
        cal = float(np.median(cal_errs))
        cells["cal_k0.05_T180"][variant] = {
            "median_err_baseline": base, "median_err_calibrator": cal,
            "calibrator_effect": float(np.log(base / cal)),
            "median_mean_max_w": float(np.median(conc))}

    # Paired bootstrap
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(seeds), size=(4000, len(seeds)))
    boot_med = {k: np.median(v[idx], axis=1) for k, v in errs.items()}
    boot_conc = {k: np.median(v[idx], axis=1) for k, v in w_conc.items()}

    def boot_eff(regime, variant, cond, kappa=KAPPA_MAIN, horizon=T_MAIN):
        base = boot_med[(regime, variant, "baseline", kappa, horizon)]
        return np.log(base / boot_med[(regime, variant, cond,
                                       kappa, horizon)])

    def boot_excess(regime, variant):
        return (boot_eff(regime, variant, "triad")
                - boot_eff(regime, variant, "observer")
                - boot_eff(regime, variant, "calibrator")
                - boot_eff(regime, variant, "healer"))

    for regime in REGIMES:
        for variant in VARIANTS:
            ex = boot_excess(regime, variant)
            main[regime][variant]["excess_ci95"] = [
                float(np.percentile(ex, 2.5)),
                float(np.percentile(ex, 97.5))]

    def ci(vals):
        return [float(np.percentile(vals, 2.5)),
                float(np.percentile(vals, 97.5))]

    diffs = {
        "P1_rescue_ramp_minus_eta_drift": ci(
            boot_eff("drift", "anticip_ramp", "triad")
            - boot_eff("drift", "eta_matched", "triad")),
        "P2_ramp_minus_mirror_drift": ci(
            boot_eff("drift", "anticip_ramp", "triad")
            - boot_eff("drift", "mirror", "triad")),
        "P3_ramp_minus_full_drift": ci(
            boot_eff("drift", "anticip_ramp", "triad")
            - boot_eff("drift", "anticip_full", "triad")),
        "P4_ramp_minus_timed_drift": ci(
            boot_eff("drift", "anticip_ramp", "triad")
            - boot_eff("drift", "anticip_timed", "triad")),
        "P5_wrong_against_minus_ramp_drift": ci(
            boot_eff("drift", "wrong_against", "triad")
            - boot_eff("drift", "anticip_ramp", "triad")),
        "P6_ramp_minus_mirror_drift_rev": ci(
            boot_eff("drift_rev", "anticip_ramp", "triad")
            - boot_eff("drift_rev", "mirror", "triad")),
        "P7_wrong_against_minus_mirror_drift_rev": ci(
            boot_eff("drift_rev", "wrong_against", "triad")
            - boot_eff("drift_rev", "mirror", "triad")),
        "P9_excess_ramp_minus_eta_drift": ci(
            boot_excess("drift", "anticip_ramp")
            - boot_excess("drift", "eta_matched")),
        "P10_cal_gain_mirror_k0.05_T180": ci(
            boot_eff("drift", "mirror", "calibrator", 0.05, 180)
            - boot_eff("drift", "original", "calibrator", 0.05, 180)),
        "P11_cal_gain_ramp_k0.05_T180": ci(
            boot_eff("drift", "anticip_ramp", "calibrator", 0.05, 180)
            - boot_eff("drift", "original", "calibrator", 0.05, 180)),
        "P12_w_conc_heuristic_minus_mirror": ci(
            boot_conc["original"] - boot_conc["mirror"]),
        "rescue_T120_ramp_minus_eta": ci(
            boot_eff("drift", "anticip_ramp", "triad", 0.01, 120)
            - boot_eff("drift", "eta_matched", "triad", 0.01, 120)),
    }

    nd, dr, rv = main["nodrift"], main["drift"], main["drift_rev"]
    cal = cells["cal_k0.05_T180"]
    claims = {
        "P1": (dr["anticip_ramp"]["log_effects"]["triad"]
               >= dr["eta_matched"]["log_effects"]["triad"] + 0.40),
        "P2": (dr["anticip_ramp"]["log_effects"]["triad"]
               >= dr["mirror"]["log_effects"]["triad"] + 0.10),
        "P3": (dr["anticip_ramp"]["log_effects"]["triad"]
               >= dr["anticip_full"]["log_effects"]["triad"] + 0.00),
        "P4": (dr["anticip_ramp"]["log_effects"]["triad"]
               >= dr["anticip_timed"]["log_effects"]["triad"] + 0.03),
        "P5": (dr["wrong_against"]["log_effects"]["triad"]
               <= dr["anticip_ramp"]["log_effects"]["triad"] - 0.40),
        "P6": (rv["anticip_ramp"]["log_effects"]["triad"]
               <= rv["mirror"]["log_effects"]["triad"] + 0.05),
        "P7": (rv["wrong_against"]["log_effects"]["triad"]
               >= rv["mirror"]["log_effects"]["triad"] + 0.10),
        "P8": (nd["anticip_ramp"]["log_effects"]["triad"]
               >= nd["eta_matched"]["log_effects"]["triad"] - 0.25),
        "P9": dr["anticip_ramp"]["excess"] >= dr["eta_matched"]["excess"] + 0.25,
        "P10": (cal["mirror"]["calibrator_effect"]
                >= cal["original"]["calibrator_effect"] + 0.20),
        "P11": (cal["anticip_ramp"]["calibrator_effect"]
                >= cal["original"]["calibrator_effect"] + 0.20),
        "P12": (cal["original"]["median_mean_max_w"]
                >= cal["mirror"]["median_mean_max_w"] + 0.10),
    }
    return {"main": main, "cells": cells, "diff_ci95": diffs,
            "claims": claims,
            "score": f"{sum(claims.values())}/{len(claims)}"}

def main():
    result = {}
    for label, seeds in [("primary", PRIMARY), ("robustness", ROBUST)]:
        result[label] = run_set(seeds)
        print(label, result[label]["score"], result[label]["claims"],
              flush=True)
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(result, f, indent=1, default=float)
    write_results_md(result)
    print("wrote results.json/results.md")


def write_results_md(r):
    lines = [
        "<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
        "<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->",
        "# Results — Exp B3: anticipation lead-time dose + lock-in cell",
        "",
        "Prereg frozen first (`prereg.md`, sha256 in `prereg.sha256`).",
        "Classical toy only; no claim about nature, brains, consciousness,",
        "history, or healing. Fresh disjoint seeds: primary 51001-51128,",
        "robustness 52001-52128 (128 each). FAILs kept; bars not moved.",
        "Exp-b M3/M5/M7 and B2 N4/N6/N11 remain FAILs; B3 bars are P1-P12.",
        "",
    ]
    for label in ("primary", "robustness"):
        d = r[label]
        lines += [f"## {label} — score {d['score']}", "",
                  f"Claims: {d['claims']}", ""]
        for regime in REGIMES:
            lines += [f"### main T=60 kappa=0.01 — {regime}", "",
                      "| variant | med err base/obs/cal/heal/cal_heal/triad "
                      "| effects obs/cal/heal/cal_heal/triad | excess "
                      "[95% CI] | pair synergy | observer increment |",
                      "|---|---|---|---|---|---|"]
            for variant in VARIANTS:
                a = d["main"][regime][variant]
                med = "/".join(f"{a['median_err'][c]:.3f}" for c in CONDS)
                eff = "/".join(f"{a['log_effects'][c]:.3f}" for c in
                               ("observer", "calibrator", "healer",
                                "cal_heal", "triad"))
                lines.append(
                    f"| {variant} | {med} | {eff} | {a['excess']:.3f} "
                    f"[{a['excess_ci95'][0]:.3f},{a['excess_ci95'][1]:.3f}] "
                    f"| {a['pair_synergy']:.3f} "
                    f"| {a['observer_increment']:.3f} |")
            lines.append("")
        lines += ["### targeted cells (drift)", "",
                  "Rescue T=120 kappa=0.01 triad effects: "
                  + ", ".join(
                      f"{v} {d['cells']['rescue_T120'][v]['triad_effect']:.3f}"
                      for v in CELL_RESCUE["variants"]),
                  "",
                  "Cal-alone kappa=0.05 T=180: effect / median mean-max-w",
                  ""]
        for variant in CELL_CAL["variants"]:
            a = d["cells"]["cal_k0.05_T180"][variant]
            lines.append(f"- {variant}: {a['calibrator_effect']:.3f} / "
                         f"{a['median_mean_max_w']:.3f}")
        lines += ["", "Key diff 95% CIs (paired bootstrap, 4000):"]
        for k, v in d["diff_ci95"].items():
            lines.append(f"- {k}: [{v[0]:.3f}, {v[1]:.3f}]")
        lines.append("")
    lines += ["## Verdicts and FAIL diagnosis",
              "",
              "Diagnosis appended post-hoc below the generated tables; "
              "bars were not moved. (Re-running audit.py regenerates "
              "the tables above and drops the appended diagnosis.)"]
    with open(os.path.join(HERE, "results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
