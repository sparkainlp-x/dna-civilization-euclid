# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Preregistered audit A+B. Classical toy only. See prereg.md (frozen first).

A: cascade threshold location vs theta lower bound a and width w.
B: triad synergy under calibrator rate/information controls.
Replicates civilization-membrane/civilization.py _cascade/_role_ablation
RNG sequence exactly for the original arms.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PRIMARY = list(range(2026122701, 2026122829))      # 128 fresh seeds
ROBUST = list(range(2026123701, 2026123829))       # 128 fresh seeds
BOOT_SEED = 20261226
N_AGENTS = 128


# ---------------- Experiment A ----------------

def cascade(rng, q0, a, w, n=256):
    """_cascade with theta ~ U(a, a+w); original is a=0.2, w=0.4."""
    theta = rng.uniform(a, a + w, n)
    cryst = np.zeros(n, bool)
    k = int(round(q0 * n))
    if k:
        cryst[rng.choice(n, k, replace=False)] = True
    for _ in range(100):
        frac = cryst.mean()
        new = cryst | (theta < frac)
        if new.sum() == cryst.sum():
            break
        cryst = new
    return float(cryst.mean())


def cascade_curve(seeds, a, w):
    lo = max(0.0, a - 0.05)
    qs = [round(lo + 0.005 * i, 3)
          for i in range(int(round((a + 0.10 - lo) / 0.005)) + 1)]
    curve = {}
    for q in qs:
        finals = [cascade(np.random.default_rng(s), q, a, w) for s in seeds]
        curve[q] = float(np.median(finals))
    return curve


def first_at_least(curve, level):
    for q in sorted(curve):
        if curve[q] >= level:
            return q
    return None


def jump_width(curve):
    """q0 distance from last median final <=0.30 to first >=0.80."""
    first_high = first_at_least(curve, 0.80)
    if first_high is None:
        return None
    lows = [q for q in sorted(curve) if q < first_high and curve[q] <= 0.30]
    if not lows:
        return None
    return round(first_high - max(lows), 3)


def experiment_a(seeds):
    arms = [(0.1, 0.4), (0.2, 0.4), (0.3, 0.4), (0.2, 0.2), (0.2, 0.8)]
    curves = {f"a{a}_w{w}": cascade_curve(seeds, a, w) for a, w in arms}
    a1, a2 = {}, {}
    for a in (0.1, 0.2, 0.3):
        curve = curves[f"a{a}_w0.4"]
        first = first_at_least(curve, 0.80)
        a1[str(a)] = {"first_q0_ge_0.80": first,
                      "pass": first is not None and a < first <= a + 0.03}
        q_below = round(a - 0.02, 3)
        a2[str(a)] = {"q0": q_below, "median_final": curve[q_below],
                      "pass": curve[q_below] <= q_below + 0.05}
    width_02 = jump_width(curves["a0.2_w0.2"])
    width_08 = jump_width(curves["a0.2_w0.8"])
    reached_08 = first_at_least(curves["a0.2_w0.8"], 0.80)
    a3 = {"width_w0.2": width_02,
          "width_w0.8": width_08,
          "first_q0_ge_0.80_w0.8": reached_08,
          "pass": (width_02 is not None and width_02 <= 0.02
                   and (reached_08 is None
                        or (width_08 is not None and width_08 >= 0.04)))}
    claims = {"A1": all(v["pass"] for v in a1.values()),
              "A2": all(v["pass"] for v in a2.values()),
              "A3": a3["pass"]}
    return {"curves": {k: {str(q): v for q, v in c.items()}
                       for k, c in curves.items()},
            "A1_detail": a1, "A2_detail": a2, "A3_detail": a3,
            "claims": claims}


# ---------------- Experiment B ----------------

def role_ablation(rng, observer, calibrator, healer, variant,
                  steps=60, sigma=0.03):
    """_role_ablation exactly; only calibrator weight update varies.

    variant: original | eta_matched | heuristic_only | leak
    """
    x = rng.normal(1.0, 0.25, N_AGENTS)
    w = np.full((N_AGENTS, 3), 1.0 / 3.0)
    bias = np.array([0.0, 0.0, 1.0])
    healthy = np.array([0.5, 0.5, 0.0])
    for _ in range(steps):
        readings = bias[None, :] + rng.normal(0, sigma, (N_AGENTS, 3))
        c = np.sum(w * readings, axis=1)
        if calibrator:
            if variant == "heuristic_only":
                mode = "heuristic"
            elif observer:
                mode = "targeted_0.05" if variant == "eta_matched" \
                    else "targeted_0.20"
            elif variant == "leak":
                mode = "targeted_0.05"
            else:
                mode = "heuristic"
            if mode == "targeted_0.20":
                w = w + 0.20 * (healthy[None, :] - w)
            elif mode == "targeted_0.05":
                w = w + 0.05 * (healthy[None, :] - w)
            else:
                disagree = np.abs(readings - c[:, None])
                w = w * np.exp(-0.05 * disagree)
                w = w / w.sum(axis=1, keepdims=True)
            x = x - 0.01 * (x - c)
        if healer:
            x = x - 0.05 * (x - c)
        x = x + rng.normal(0, 0.001, N_AGENTS)
    return float(np.median(np.abs(x)))


CONDS = {"baseline": (False, False, False),
         "observer": (True, False, False),
         "calibrator": (False, True, False),
         "healer": (False, False, True),
         "triad": (True, True, True)}
VARIANTS = ["original", "eta_matched", "heuristic_only", "leak"]


def effects_from_medians(med):
    eff = {k: float(np.log(med["baseline"] / med[k])) for k in CONDS}
    singles = eff["observer"] + eff["calibrator"] + eff["healer"]
    return eff, singles, eff["triad"] - singles, \
        (eff["triad"] / singles if singles > 0 else None)


def experiment_b(seeds):
    errs = {v: {c: np.array([role_ablation(np.random.default_rng(s),
                                            *CONDS[c], v) for s in seeds])
                for c in CONDS} for v in VARIANTS}
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, len(seeds), size=(4000, len(seeds)))
    out = {}
    for v in VARIANTS:
        med = {c: float(np.median(errs[v][c])) for c in CONDS}
        eff, singles, excess, ratio = effects_from_medians(med)
        boot_excess, boot_ratio = [], []
        boot_med = {c: np.median(errs[v][c][idx], axis=1) for c in CONDS}
        for i in range(4000):
            m = {c: boot_med[c][i] for c in CONDS}
            _, _, ex, ra = effects_from_medians(m)
            boot_excess.append(ex)
            if ra is not None:
                boot_ratio.append(ra)
        out[v] = {
            "median_err": med, "log_effects": eff,
            "sum_singles": singles, "excess": excess, "ratio_derived": ratio,
            "excess_ci95": [float(np.percentile(boot_excess, 2.5)),
                            float(np.percentile(boot_excess, 97.5))],
            "ratio_ci95": ([float(np.percentile(boot_ratio, 2.5)),
                            float(np.percentile(boot_ratio, 97.5))]
                           if boot_ratio else None),
        }
    claims = {
        "B1": out["original"]["excess"] > 0.25,
        "B2": out["eta_matched"]["excess"] > 0.25,
        "B3": -0.25 <= out["heuristic_only"]["excess"] <= 0.25,
        "B4": (out["leak"]["log_effects"]["calibrator"]
               >= out["original"]["log_effects"]["calibrator"] + 0.2),
    }
    return {"variants": out, "claims": claims}


def main():
    result = {}
    for label, seeds in [("primary", PRIMARY), ("robustness", ROBUST)]:
        result[label] = {"A": experiment_a(seeds), "B": experiment_b(seeds)}
        print(label, "A", result[label]["A"]["claims"],
              "B", result[label]["B"]["claims"])
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(result, f, indent=1, default=float)
    write_results_md(result)
    print("wrote results.json/results.md")


def write_results_md(r):
    lines = [
        "<!-- SPDX-License-Identifier: AGPL-3.0-only -->",
        "<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->",
        "# Results — cascade de-artifacting + triad eta-fixed audit",
        "",
        "Prereg frozen first (`prereg.md`). Classical toy only; no claim",
        "about history, trauma/healing, consciousness, or nature.",
        "Fresh disjoint seeds: primary 2026122701-2026122828,",
        "robustness 2026123701-2026123828 (128 each). FAILs kept.",
        "",
    ]
    for label in ("primary", "robustness"):
        a, b = r[label]["A"], r[label]["B"]
        lines += [f"## {label}", "",
                  f"A claims: {a['claims']}  |  B claims: {b['claims']}", "",
                  "### A detail",
                  f"- A1 first q0 median>=0.80 by a: " +
                  ", ".join(f"a={k}: {v['first_q0_ge_0.80']}"
                            for k, v in a["A1_detail"].items()),
                  f"- A2 median final at q0=a-0.02: " +
                  ", ".join(f"a={k}: {v['median_final']:.3f} "
                            f"(q0={v['q0']})"
                            for k, v in a["A2_detail"].items()),
                  f"- A3 jump width w=0.2: {a['A3_detail']['width_w0.2']}; "
                  f"w=0.8: {a['A3_detail']['width_w0.8']} "
                  f"(first>=0.80 at "
                  f"{a['A3_detail']['first_q0_ge_0.80_w0.8']})",
                  "", "Curves (q0: median final):"]
        for arm, curve in a["curves"].items():
            pts = " ".join(f"{q}:{v:.3f}" for q, v in curve.items())
            lines.append(f"- {arm}: {pts}")
        lines += ["", "### B detail",
                  "| variant | med err base/obs/cal/heal/triad | "
                  "effects obs/cal/heal/triad | sum | excess [95% CI] | "
                  "ratio [95% CI] |",
                  "|---|---|---|---|---|---|"]
        for v in VARIANTS:
            d = b["variants"][v]
            med = "/".join(f"{d['median_err'][c]:.3f}" for c in CONDS)
            eff = "/".join(f"{d['log_effects'][c]:.3f}"
                           for c in ("observer", "calibrator",
                                     "healer", "triad"))
            ratio = (f"{d['ratio_derived']:.3f} "
                     f"[{d['ratio_ci95'][0]:.3f},{d['ratio_ci95'][1]:.3f}]"
                     if d["ratio_derived"] is not None else "n/a")
            lines.append(
                f"| {v} | {med} | {eff} | {d['sum_singles']:.3f} | "
                f"{d['excess']:.3f} [{d['excess_ci95'][0]:.3f},"
                f"{d['excess_ci95'][1]:.3f}] | {ratio} |")
        lines.append("")
    lines += ["## Law (toy)",
              "See parent report; numbers above are the record. "
              "Bars were not moved."]
    with open(os.path.join(HERE, "results.md"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
