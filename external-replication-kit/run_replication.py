# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""One-command external-replication runner. Classical toys only.

Usage:
  python3 run_replication.py --seeds seeds.json --out report.json
  python3 run_replication.py --make-dummy-seeds dummy.json   # dry-run only
  python3 run_replication.py --derive-seeds "my secret phrase" --out-seeds seeds.json
      # hash-chained self-seeding (Path B in SEED-COMMITMENT.md):
      # commit sha256(seeds.json) publicly BEFORE running, then run.

Seeds file format: {"sets": {"set1": [128 ints], "set2": [128 ints]},
                    "dna_sets": {"set1": [192 ints], "set2": [192 ints]}}
If dna_sets absent, first 192 of an extended derivation are NOT invented:
the runner errors. Generate both with --make-dummy-seeds / --derive-seeds,
or use the sealed file released by Jean (Path A).

Scoring: PASS/FAIL per claim vs the FROZEN bar in claims.json, plus
matches_expected (ceiling FAILs are expected to FAIL again; a ceiling
claim flipping to PASS is a finding, not a silent win).
"""
import argparse, hashlib, importlib.util, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))

def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, rel))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def derive(phrase):
    """Hash-chained seeds: seed_i = int(sha256(phrase|i)[:8]) mod 2^31."""
    def gen(tag, n):
        out, i = [], 0
        while len(out) < n:
            h = hashlib.sha256(f"{phrase}|{tag}|{i}".encode()).hexdigest()
            v = int(h[:8], 16) % (2**31 - 1000000)
            if v not in out: out.append(v)
            i += 1
        return out
    return {"sets": {"set1": gen("main1", 128), "set2": gen("main2", 128)},
            "dna_sets": {"set1": gen("dna1", 192), "set2": gen("dna2", 192)},
            "derivation": "sha256(phrase|tag|i) first 8 hex mod (2^31-1000000); phrase withheld until report"}

def run_family(fam, seeds, dna_seeds):
    if fam == "a3":
        m = load("a3", "experiments/a3/audit.py")
        c = m.evaluate_claims(m.aggregate(seeds))
        return {k: {"pass": v["pass"], "value": v["value"], "bar": v["bar"]} for k, v in c.items()}
    if fam == "e3":
        m = load("e3", "experiments/e3/audit.py"); r = m.run_set(seeds)
        vals = {"E3-1": r["ungated_over_raw_by_lag_delta0"][6:9], "E3-2": r["max_gated_over_raw"],
                "E3-3": [r["retention_L0"], r["retention_L2"]], "E3-4": r["confidence_auc_block_ratio"],
                "E3-5": [r["accept_m0_blocks"], r["accept_8le_absm_le12_blocks"]],
                "E3-6": r["danger_mean_gated"] / r["danger_mean_ungated"],
                "E3-7": r["static_mse"] / r["raw_mse"], "E3-8": r["oracle_mse"] / r["raw_mse"],
                "E3-9": [r["peak_lag_delta0"], r["peak_ungated_over_raw"], r["ungated_L24_over_raw"]],
                "E3-10": r["asym"]["accept_count_blocks"],
                "E3-11": [r["sigma_hat_block_stats"]["block_median_ratio_to_true"],
                          r["sigma_hat_block_stats"]["block_iqr_over_median"]]}
        return {k: {"pass": bool(v), "value": vals[k]} for k, v in r["checks"].items()}
    if fam == "b3":
        m = load("b3", "experiments/b3/audit.py"); r = m.run_set(seeds)
        dr, rv, nd = r["main"]["drift"], r["main"]["drift_rev"], r["main"]["nodrift"]
        cal = r["cells"]["cal_k0.05_T180"]
        vals = {"P1": dr["anticip_ramp"]["log_effects"]["triad"] - dr["eta_matched"]["log_effects"]["triad"],
                "P2": dr["anticip_ramp"]["log_effects"]["triad"] - dr["mirror"]["log_effects"]["triad"],
                "P3": dr["anticip_ramp"]["log_effects"]["triad"] - dr["anticip_full"]["log_effects"]["triad"],
                "P4": dr["anticip_ramp"]["log_effects"]["triad"] - dr["anticip_timed"]["log_effects"]["triad"],
                "P5": dr["wrong_against"]["log_effects"]["triad"] - dr["anticip_ramp"]["log_effects"]["triad"],
                "P6": rv["anticip_ramp"]["log_effects"]["triad"] - rv["mirror"]["log_effects"]["triad"],
                "P7": rv["wrong_against"]["log_effects"]["triad"] - rv["mirror"]["log_effects"]["triad"],
                "P8": nd["anticip_ramp"]["log_effects"]["triad"] - nd["eta_matched"]["log_effects"]["triad"],
                "P9": dr["anticip_ramp"]["excess"] - dr["eta_matched"]["excess"],
                "P10": cal["mirror"]["calibrator_effect"] - cal["original"]["calibrator_effect"],
                "P11": cal["anticip_ramp"]["calibrator_effect"] - cal["original"]["calibrator_effect"],
                "P12": cal["original"]["median_mean_max_w"] - cal["mirror"]["median_mean_max_w"],
                "excess_best_drift_anticip_full": dr["anticip_full"]["excess"]}
        return {k: {"pass": bool(v), "value": vals.get(k)} for k, v in r["claims"].items()} | \
               {"_extra": {"value": vals["excess_best_drift_anticip_full"], "note": "best drift excess; ceiling claim: stays negative"}}
    if fam == "d3":
        m = load("d3", "experiments/d3/audit.py")
        agg = m.aggregate([m.run_seed(s) for s in seeds]); c = m.evaluate(agg)
        return {k: {"pass": bool(v), "value": None} for k, v in c.items()} | \
               {"_extra": {"value": agg["admission_max_diff_worst_seed_cell"], "note": "authority invariance worst diff; must be exactly 0.0"}}
    if fam == "cascade-triad":
        m = load("ct", "experiments/cascade-triad/audit.py")
        a, b = m.experiment_a(seeds), m.experiment_b(seeds)
        out = {f"CT-{k}": {"pass": bool(v), "value": None} for k, v in a["claims"].items()}
        out |= {f"CT-{k}": {"pass": bool(v),
                "value": b["variants"]["original"]["excess"] if k == "B1" else
                         b["variants"]["eta_matched"]["excess"] if k == "B2" else
                         b["variants"]["heuristic_only"]["excess"] if k == "B3" else
                         b["variants"]["leak"]["log_effects"]["calibrator"] - b["variants"]["original"]["log_effects"]["calibrator"]}
                for k, v in b["claims"].items()}
        out["_extra"] = {"value": a["A1_detail"], "note": "cascade ignition q0 by a (threshold=bound check)"}
        return out
    if fam == "equal-budget-holo":
        import numpy as np
        m = load("eb", "experiments/equal-budget-holo/audit.py")
        med = {}
        for frac in (0.75, 0.50):
            for arm in m.ARMS:
                med[(frac, arm)] = float(np.median(m.run_arm(arm, seeds, frac)))
        claims = {
            "EB-C1": med[(0.75, "holo_full_B128")] > med[(0.75, "fragment_B128")],
            "EB-C2": min(med[(0.75, "holo_projection_B128")], med[(0.75, "holo_shard_B128")]) <= med[(0.75, "fragment_B128")] - 0.05,
            "EB-C3": med[(0.75, "original_holo_B4096_UNEQUAL_ref")] <= 0.12,
            "EB-C4": med[(0.50, "fragment_B128")] <= med[(0.50, "holo_full_B128")]}
        vals = {"EB-C1": med[(0.75, "holo_full_B128")], "EB-C2": min(med[(0.75, "holo_projection_B128")], med[(0.75, "holo_shard_B128")]),
                "EB-C3": med[(0.75, "original_holo_B4096_UNEQUAL_ref")], "EB-C4": med[(0.50, "fragment_B128")]}
        return {k: {"pass": bool(v), "value": vals[k]} for k, v in claims.items()} | \
               {"_extra": {"value": {f"{f}_{a}": v for (f, a), v in med.items()}, "note": "all median RMSE; best equal-budget at 75% is holo_full"}}
    if fam == "companion-break":
        m = load("cb", "experiments/companion-break/audit.py"); r = m.run_set(seeds)
        t, b = r["triad_shuffle"], r["budget_swap"]
        vals = {"CB-R1": t["excess_unshuffled"], "CB-R2": t["excess_alignment_shuffled"],
                "CB-R3": t["excess_cross_run_shuffled"], "CB-R4": t["excess_label_shuffled"],
                "CB-B1": b["median_rmse"]["holo_B4096"], "CB-B2": b["median_rmse"]["holo_B128"],
                "CB-B3": b["median_rmse"]["fragment_B4096"], "CB-B4": b["stored_scalar_counts"]}
        ordered = [t["claims"]["R1_unshuffled_gt_0.80"],
                   t["claims"]["R2_alignment_collapses"],
                   t["claims"]["R3_cross_run_collapses"],
                   t["claims"]["R4_label_identity"],
                   b["claims"]["B1_holo_B4096_le_0.12"],
                   b["claims"]["B2_holo_B128_ge_0.35"],
                   b["claims"]["B3_fragment_B4096_le_0.20"],
                   b["claims"]["B4_exact_counts"]]
        keys = ["CB-R1", "CB-R2", "CB-R3", "CB-R4", "CB-B1", "CB-B2", "CB-B3", "CB-B4"]
        return {k: {"pass": bool(v), "value": vals[k]}
                for k, v in zip(keys, ordered)} | \
               {"_extra": {"value": {"triad": t, "budget": b},
                           "note": "CB-R3 cross-run shuffle expected FAIL kept: c target is common truth, pairing shuffle does not collapse excess; alignment shuffle does"}}
    if fam == "r3-seed-specific":
        m = load("r3", "experiments/r3-seed-specific/audit.py"); r = m.run_set(seeds)
        ss, ct = r["seed_specific"], r["common_truth_control"]
        vals = {"R3S-S1": ss["excess_unshuffled"], "R3S-S2": ss["excess_alignment_shuffled"],
                "R3S-S3": ss["excess_cross_run_shuffled"], "R3S-S4": ss["excess_label_shuffled"],
                "R3S-S5": ct["excess_cross_run_shuffled"]}
        return {f"R3S-{k.split('_')[0]}": {"pass": bool(v), "value": vals[f"R3S-{k.split('_')[0]}"]}
                for k, v in r["claims"].items()} | \
               {"_extra": {"value": {"seed_specific": ss, "common_truth_control": ct},
                           "note": "pinned in 76-claim kit v2; companion-break CB-R3 FAIL kept"}}
    if fam == "dna-locality":
        m = load("dna", "experiments/dna-locality/audit.py"); r = m.evaluate(dna_seeds)
        keys = {"D1": "coarse", "D2": "fine", "D3": "diff_of_margins", "D4": "static_minus_sched", "D5": "sched_minus_random"}
        return {f"DNA-{k}": {"pass": bool(v), "value": r["margins"][keys[k]]["mean"],
                "ci95": r["margins"][keys[k]]["ci95"]} for k, v in r["claims"].items()}
    raise ValueError(fam)

FAMILIES = ["a3", "e3", "b3", "d3", "cascade-triad", "equal-budget-holo", "dna-locality", "companion-break", "r3-seed-specific"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds"); ap.add_argument("--out", default="replication-report.json")
    ap.add_argument("--make-dummy-seeds"); ap.add_argument("--derive-seeds"); ap.add_argument("--out-seeds")
    ap.add_argument("--families", default=",".join(FAMILIES))
    ap.add_argument("--expect-sha256",
                    help="commitment SHA-256 of the seeds file; verified "
                         "BEFORE any metric, mismatch exits nonzero")
    a = ap.parse_args()
    if a.make_dummy_seeds:
        json.dump(derive("DUMMY-DRY-RUN-NOT-EXTERNAL"), open(a.make_dummy_seeds, "w"), indent=1)
        print("dummy seeds written (INTERNAL DRY-RUN ONLY)"); return
    if a.derive_seeds:
        s = derive(a.derive_seeds); json.dump(s, open(a.out_seeds or "seeds.json", "w"), indent=1)
        print("seeds written; COMMIT sha256 of that file publicly BEFORE running:")
        print(hashlib.sha256(open(a.out_seeds or "seeds.json", "rb").read()).hexdigest()); return
    if not a.seeds: ap.error("--seeds required")
    seed_bytes = open(a.seeds, "rb").read()
    actual_sha = hashlib.sha256(seed_bytes).hexdigest()
    if a.expect_sha256 and actual_sha != a.expect_sha256.strip().lower():
        print(f"HASH MISMATCH: seeds file sha256 {actual_sha} != "
              f"commitment {a.expect_sha256.strip().lower()}; "
              "refusing to compute any metric", file=sys.stderr)
        sys.exit(2)
    seeds = json.loads(seed_bytes)
    # Seed-file integrity BEFORE any metric: schema, uniqueness, disjoint sets.
    try:
        groups = [seeds["sets"]["set1"], seeds["sets"]["set2"],
                  seeds["dna_sets"]["set1"], seeds["dna_sets"]["set2"]]
    except Exception:
        print("SEED SCHEMA ERROR: need sets.set1/set2 and dna_sets.set1/set2",
              file=sys.stderr); sys.exit(2)
    for g in groups:
        if not g or not all(isinstance(v, int) for v in g) or len(set(g)) != len(g):
            print("SEED SCHEMA ERROR: each set must be non-empty unique ints",
                  file=sys.stderr); sys.exit(2)
    if set(groups[0]) & set(groups[1]) or set(groups[2]) & set(groups[3]):
        print("SEED OVERLAP ERROR: set1/set2 must be disjoint (seed sensitivity)",
              file=sys.stderr); sys.exit(2)
    claims = {c["id"]: c for c in json.load(open(os.path.join(HERE, "claims.json")))["claims"]}
    report = {"label": "replication run (label INTERNAL DRY-RUN yourself if seeds are dummy/internal)",
              "seeds_sha256": hashlib.sha256(seed_bytes).hexdigest(),
              "python": sys.version, "started_unix": time.time(), "sets": {}}
    try:
        import numpy; report["numpy"] = numpy.__version__
    except Exception as e: report["numpy"] = f"missing: {e}"
    for set_name in ("set1", "set2"):
        report["sets"][set_name] = {}
        for fam in a.families.split(","):
            t0 = time.time()
            res = run_family(fam, seeds["sets"][set_name], seeds["dna_sets"][set_name])
            for cid, r in res.items():
                if cid in claims:
                    r["expected_pass"] = claims[cid]["expected_pass"]
                    r["matches_expected"] = (r["pass"] == claims[cid]["expected_pass"])
            report["sets"][set_name][fam] = {"seconds": round(time.time() - t0, 1), "claims": res}
            scored = [r for k, r in res.items() if not k.startswith("_")]
            pinned = [r for r in scored if "matches_expected" in r]
            print(set_name, fam, f"{sum(r['pass'] for r in scored)}/{len(scored)} PASS vs frozen bars;",
                  f"{sum(r['matches_expected'] for r in pinned)}/{len(pinned)} pinned match expected verdict pattern",
                  f"({report['sets'][set_name][fam]['seconds']}s)")
    report["total_seconds"] = round(time.time() - report["started_unix"], 1)
    json.dump(report, open(a.out, "w"), indent=1, default=str)
    print("wrote", a.out, "total", report["total_seconds"], "s")

if __name__ == "__main__":
    main()
