<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — Experiment A2: velocity-aware damped tracked anchor with drift gate

Classical toy simulation ONLY; metaphors only; no nature/quantum/brain/consciousness/genetics claim. Zero external replication. Local only, nothing pushed.
Preregistration frozen before code: `prereg.md` sha256 `e5491811e3cfca9c4e93af413efe74588a066a56c531eabf206edce305ab41a3`. Bars never moved; FAILs kept. Exp-a 2x wrong-calibration claim retired (see prereg); C9 tests the scoped 4x claim.

## Primary set — seeds 51001..51128 (128 replicates): score 11/12

| arm | MSE | diversity ratio | assignment |
|---|---|---|---|
| static | 0.056431 | 0.9690 | 1.0000 |
| tracked | 0.009696 | 0.9980 | 1.0000 |
| oracle | 0.006546 | 0.9993 | 1.0000 |
| single | 0.580966 | 0.2000 | 0.4141 |
| danger | 0.010238 | 0.9995 | 1.0000 |
| legacy | 0.015937 | 0.9962 | 1.0000 |
| ungated | 0.009696 | 0.9980 | 1.0000 |
| novel | 0.009765 | 0.9977 | 1.0000 |
| static0 | 0.005745 | 1.0000 | 1.0000 |
| tracked0 | 0.005745 | 1.0000 | 1.0000 |
| ungated0 | 0.006665 | 1.0005 | 1.0000 |
| legacy0 | 0.010673 | 1.0030 | 1.0000 |

| claim | value | bar | verdict |
|---|---|---|---|
| C1_tracked_beats_static | 0.1718 | <= 0.30 | PASS |
| C2_tracked_near_oracle | 1.4813 | <= 2.00 | PASS |
| C3_drift_bites_static | 8.6206 | >= 3.00 | PASS |
| C4_no_harm_no_drift | 1.0000 | <= 1.35 | PASS |
| C5_tracked_diversity | 0.9980 | >= 0.90 | PASS |
| C6_single_diversity_collapse | 0.2000 | <= 0.40 | PASS |
| C7_tracked_assignment | 1.0000 | >= 0.95 | PASS |
| C8_single_assignment_damage | 0.5859 | >= 0.15 | PASS |
| C9_wrong_calibration_4x_hurts | 1.0558 | >= 1.20 | FAIL |
| C10_clip_tax_addressed | 0.0001 | <= 0.01 | PASS |
| C11_gate_opens_under_drift | 1.0000 | >= 0.90 | PASS |
| C12_gate_abstains_no_drift | 0.0000 | <= 0.05 | PASS |

FAILs kept: C9_wrong_calibration_4x_hurts

## Robustness set — seeds 52001..52128 (128 replicates): score 11/12

| arm | MSE | diversity ratio | assignment |
|---|---|---|---|
| static | 0.057475 | 0.9630 | 0.9991 |
| tracked | 0.009671 | 0.9961 | 1.0000 |
| oracle | 0.006504 | 0.9983 | 1.0000 |
| single | 0.600181 | 0.1998 | 0.3962 |
| danger | 0.010275 | 0.9977 | 1.0000 |
| legacy | 0.016062 | 0.9926 | 1.0000 |
| ungated | 0.009671 | 0.9961 | 1.0000 |
| novel | 0.009735 | 0.9957 | 1.0000 |
| static0 | 0.005702 | 0.9999 | 1.0000 |
| tracked0 | 0.005702 | 0.9999 | 1.0000 |
| ungated0 | 0.006619 | 1.0001 | 1.0000 |
| legacy0 | 0.010678 | 1.0011 | 1.0000 |

| claim | value | bar | verdict |
|---|---|---|---|
| C1_tracked_beats_static | 0.1683 | <= 0.30 | PASS |
| C2_tracked_near_oracle | 1.4868 | <= 2.00 | PASS |
| C3_drift_bites_static | 8.8365 | >= 3.00 | PASS |
| C4_no_harm_no_drift | 1.0000 | <= 1.35 | PASS |
| C5_tracked_diversity | 0.9961 | >= 0.90 | PASS |
| C6_single_diversity_collapse | 0.1998 | <= 0.40 | PASS |
| C7_tracked_assignment | 1.0000 | >= 0.95 | PASS |
| C8_single_assignment_damage | 0.6038 | >= 0.15 | PASS |
| C9_wrong_calibration_4x_hurts | 1.0625 | >= 1.20 | FAIL |
| C10_clip_tax_addressed | 0.0001 | <= 0.01 | PASS |
| C11_gate_opens_under_drift | 1.0000 | >= 0.90 | PASS |
| C12_gate_abstains_no_drift | 0.0000 | <= 0.05 | PASS |

FAILs kept: C9_wrong_calibration_4x_hurts

## Exploratory (no claims, no bars)

- primary: legacy MSE 0.015937 (clip 0.3060), legacy0 MSE 0.010673 (clip 0.3063); ungated MSE 0.009696, ungated0/static0 1.1601; novel (no velocity) MSE 0.009765 vs tracked 0.009696; danger clip 0.0001, danger gate-open 1.0000; tracked gate-open 1.0000 mean opening t 40.1, tracked0 gate-open 0.0000; per-seed MSE sd tracked 0.000790, static 0.011219, danger 0.000954.
- robustness: legacy MSE 0.016062 (clip 0.3055), legacy0 MSE 0.010678 (clip 0.3060); ungated MSE 0.009671, ungated0/static0 1.1608; novel (no velocity) MSE 0.009735 vs tracked 0.009671; danger clip 0.0001, danger gate-open 1.0000; tracked gate-open 1.0000 mean opening t 38.6, tracked0 gate-open 0.0000; per-seed MSE sd tracked 0.000807, static 0.008182, danger 0.001018.

Anything noticed in the exploratory lines is a hypothesis for a future preregistration, not a result of this one. No post-hoc claim upgrades.


## Provenance note (implementation, not results)

The first execution of audit.py contained an implementation bug
(`name in mirrors` tested a string against integer arm indices, so the
new-mirror arms never updated and ungated was exactly static). That run
was discarded in full; the bug was fixed to implement the frozen
preregistration, a regression test (tracked/ungated MSE != static MSE)
was added, and the results above are from the corrected code. No
parameter, bar, or seed was changed. Separately, the preregistration's
analytic estimate of steady-state home-estimate error var (~0.0015)
was low: exact covariance iteration gives 0.0036 (calibrated) /
0.0126 (danger). The gate nevertheless abstained on every no-drift
symbol in both sets (C12 value 0.0000) and opened on every drift
symbol (C11 value 1.0000, mean opening t ~40).
