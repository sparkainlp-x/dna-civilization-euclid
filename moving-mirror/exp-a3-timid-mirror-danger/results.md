<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — Experiment A3: timid-mirror danger (drift-rate under-calibration)

Classical toy simulation ONLY; metaphors only; no nature/quantum/brain/consciousness/genetics claim. Zero external replication. Local only, nothing pushed.
Preregistration frozen before code: `prereg.md` sha256 `5690269d7bca60462006566b25e734840fa47e6d845d10c035c7365af102b52f`. Bars never moved; FAILs kept. Beta-axis danger retired per A2 K3 (see prereg); C9 tests drift-rate under-calibration q_hat=q/16.

## Primary set — seeds 61001..61128 (128 replicates): score 12/12

| arm | MSE | diversity ratio | assignment |
|---|---|---|---|
| static | 0.058042 | 0.9650 | 1.0000 |
| tracked | 0.009816 | 0.9965 | 1.0000 |
| oracle | 0.006582 | 0.9986 | 1.0000 |
| single | 0.587631 | 0.2001 | 0.4282 |
| danger | 0.012360 | 0.9896 | 1.0000 |
| betadanger | 0.010405 | 0.9983 | 1.0000 |
| legacy | 0.016351 | 0.9914 | 1.0000 |
| ungated | 0.009816 | 0.9965 | 1.0000 |
| novel | 0.009887 | 0.9960 | 1.0000 |
| static0 | 0.005715 | 1.0002 | 1.0000 |
| tracked0 | 0.005715 | 1.0002 | 1.0000 |
| ungated0 | 0.006601 | 1.0003 | 1.0000 |
| legacy0 | 0.010638 | 1.0004 | 1.0000 |

| claim | value | bar | verdict |
|---|---|---|---|
| C1_tracked_beats_static | 0.1691 | <= 0.30 | PASS |
| C2_tracked_near_oracle | 1.4913 | <= 2.00 | PASS |
| C3_drift_bites_static | 8.8178 | >= 3.00 | PASS |
| C4_no_harm_no_drift | 1.0000 | <= 1.35 | PASS |
| C5_tracked_diversity | 0.9965 | >= 0.90 | PASS |
| C6_single_diversity_collapse | 0.2001 | <= 0.40 | PASS |
| C7_tracked_assignment | 1.0000 | >= 0.95 | PASS |
| C8_single_assignment_damage | 0.5718 | >= 0.15 | PASS |
| C9_timid_mirror_danger_q16 | 1.2591 | >= 1.20 | PASS |
| C10_clip_tax_addressed | 0.0001 | <= 0.01 | PASS |
| C11_gate_opens_under_drift | 1.0000 | >= 0.90 | PASS |
| C12_gate_abstains_no_drift | 0.0000 | <= 0.05 | PASS |

FAILs kept: none

## Robustness set — seeds 62001..62128 (128 replicates): score 12/12

| arm | MSE | diversity ratio | assignment |
|---|---|---|---|
| static | 0.058221 | 0.9657 | 1.0000 |
| tracked | 0.009689 | 0.9971 | 1.0000 |
| oracle | 0.006515 | 0.9986 | 1.0000 |
| single | 0.581975 | 0.1998 | 0.4260 |
| danger | 0.012226 | 0.9916 | 1.0000 |
| betadanger | 0.010274 | 0.9987 | 1.0000 |
| legacy | 0.016000 | 0.9945 | 1.0000 |
| ungated | 0.009689 | 0.9971 | 1.0000 |
| novel | 0.009764 | 0.9967 | 1.0000 |
| static0 | 0.005702 | 0.9999 | 1.0000 |
| tracked0 | 0.005702 | 0.9999 | 1.0000 |
| ungated0 | 0.006595 | 1.0005 | 1.0000 |
| legacy0 | 0.010571 | 1.0025 | 1.0000 |

| claim | value | bar | verdict |
|---|---|---|---|
| C1_tracked_beats_static | 0.1664 | <= 0.30 | PASS |
| C2_tracked_near_oracle | 1.4872 | <= 2.00 | PASS |
| C3_drift_bites_static | 8.9363 | >= 3.00 | PASS |
| C4_no_harm_no_drift | 1.0000 | <= 1.35 | PASS |
| C5_tracked_diversity | 0.9971 | >= 0.90 | PASS |
| C6_single_diversity_collapse | 0.1998 | <= 0.40 | PASS |
| C7_tracked_assignment | 1.0000 | >= 0.95 | PASS |
| C8_single_assignment_damage | 0.5740 | >= 0.15 | PASS |
| C9_timid_mirror_danger_q16 | 1.2619 | >= 1.20 | PASS |
| C10_clip_tax_addressed | 0.0001 | <= 0.01 | PASS |
| C11_gate_opens_under_drift | 1.0000 | >= 0.90 | PASS |
| C12_gate_abstains_no_drift | 0.0000 | <= 0.05 | PASS |

FAILs kept: none

## Exploratory (no claims, no bars)

- primary: legacy MSE 0.016351 (clip 0.3059), legacy0 MSE 0.010638 (clip 0.3059); ungated MSE 0.009816, ungated0/static0 1.1550; novel (no velocity) MSE 0.009887 vs tracked 0.009816; danger clip 0.0001, danger gate-open 1.0000; tracked gate-open 1.0000 mean opening t 39.3, tracked0 gate-open 0.0000; per-seed MSE sd tracked 0.000705, static 0.010316, danger 0.001220.
- robustness: legacy MSE 0.016000 (clip 0.3055), legacy0 MSE 0.010571 (clip 0.3056); ungated MSE 0.009689, ungated0/static0 1.1566; novel (no velocity) MSE 0.009764 vs tracked 0.009689; danger clip 0.0000, danger gate-open 0.9974; tracked gate-open 1.0000 mean opening t 40.2, tracked0 gate-open 0.0000; per-seed MSE sd tracked 0.000883, static 0.009992, danger 0.001520.

Anything noticed in the exploratory lines is a hypothesis for a future preregistration, not a result of this one. No post-hoc claim upgrades.

