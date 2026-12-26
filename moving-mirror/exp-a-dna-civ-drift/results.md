<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — Experiment A: moving-mirror self-tracking anchor under drifting meaning-homes

Classical toy simulation ONLY; metaphors only; no nature/quantum/brain/consciousness/genetics claim. Zero external replication. Local only, nothing pushed.
Preregistration frozen before code: `prereg.md` sha256 `e8fa9eb7339ff8e317fdb95901d9c5408453da08610f4d3994eab1e356597744`. Bars never moved; FAILs kept.

## Primary set — seeds 41001..41128 (128 replicates): score 6/9

| arm | MSE | diversity ratio | assignment |
|---|---|---|---|
| static | 0.056937 | 0.9642 | 1.0000 |
| tracked | 0.016112 | 0.9934 | 1.0000 |
| oracle | 0.006527 | 0.9986 | 1.0000 |
| single | 0.573508 | 0.1998 | 0.4358 |
| danger | 0.018325 | 0.9941 | 1.0000 |
| static0 | 0.005736 | 0.9998 | 1.0000 |
| tracked0 | 0.010662 | 1.0019 | 1.0000 |

| claim | value | bar | verdict |
|---|---|---|---|
| C1_tracked_beats_static | 0.2830 | <= 0.35 | PASS |
| C2_tracked_near_oracle | 2.4685 | <= 2.00 | FAIL |
| C3_drift_bites_static | 8.7232 | >= 3.00 | PASS |
| C4_no_harm_no_drift | 1.8587 | <= 1.35 | FAIL |
| C5_tracked_diversity | 0.9934 | >= 0.70 | PASS |
| C6_single_diversity_collapse | 0.1998 | <= 0.40 | PASS |
| C7_tracked_assignment | 1.0000 | >= 0.90 | PASS |
| C8_single_assignment_damage | 0.5642 | >= 0.15 | PASS |
| C9_wrong_calibration_hurts | 1.1373 | >= 1.20 | FAIL |

FAILs kept: C2_tracked_near_oracle, C4_no_harm_no_drift, C9_wrong_calibration_hurts

## Robustness set — seeds 42001..42128 (128 replicates): score 6/9

| arm | MSE | diversity ratio | assignment |
|---|---|---|---|
| static | 0.056504 | 0.9654 | 1.0000 |
| tracked | 0.016065 | 0.9958 | 1.0000 |
| oracle | 0.006518 | 0.9988 | 1.0000 |
| single | 0.587400 | 0.2001 | 0.4042 |
| danger | 0.018516 | 0.9977 | 1.0000 |
| static0 | 0.005700 | 1.0001 | 1.0000 |
| tracked0 | 0.010716 | 1.0038 | 1.0000 |

| claim | value | bar | verdict |
|---|---|---|---|
| C1_tracked_beats_static | 0.2843 | <= 0.35 | PASS |
| C2_tracked_near_oracle | 2.4646 | <= 2.00 | FAIL |
| C3_drift_bites_static | 8.6685 | >= 3.00 | PASS |
| C4_no_harm_no_drift | 1.8800 | <= 1.35 | FAIL |
| C5_tracked_diversity | 0.9958 | >= 0.70 | PASS |
| C6_single_diversity_collapse | 0.2001 | <= 0.40 | PASS |
| C7_tracked_assignment | 1.0000 | >= 0.90 | PASS |
| C8_single_assignment_damage | 0.5958 | >= 0.15 | PASS |
| C9_wrong_calibration_hurts | 1.1526 | >= 1.20 | FAIL |

FAILs kept: C2_tracked_near_oracle, C4_no_harm_no_drift, C9_wrong_calibration_hurts

## Exploratory (no claims, no bars)

- primary: clip-binding fraction tracked 0.306055, danger 0.738776, tracked0 0.306264; per-seed MSE sd tracked 0.002010, static 0.011195, danger 0.002663.
- robustness: clip-binding fraction tracked 0.305346, danger 0.738855, tracked0 0.305487; per-seed MSE sd tracked 0.001861, static 0.010566, danger 0.002421.

Anything noticed in the exploratory lines is a hypothesis for a future preregistration, not a result of this one. No post-hoc claim upgrades.

