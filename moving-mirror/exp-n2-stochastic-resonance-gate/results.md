<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — Experiment N2: stochastic-resonance drift gate vs matched threshold

Classical toy simulation ONLY; metaphors only; no nature/quantum/brain/consciousness claim. Zero external replication.
Preregistration frozen before code: `prereg.md` sha256 `a65b46218e8a1d820cd3a209f75ee3eda9eb35605112797c60b81db7b9c73658`. Bars never moved; FAILs kept. Small drift sd 0.008, primary metric time-averaged MSE t=1..200, SR eta var 0.005 on gate statistic, matched gate threshold 0.005.

## Primary set — seeds 83001..83128 (128 replicates): score 7/10

| arm | avgMSE | finalMSE | gate_open | open_time |
|---|---|---|---|---|
| static_s | 0.010377 | 0.013707 | nan | nan |
| oracle_s | 0.006390 | 0.005858 | nan | nan |
| tracked_s | 0.008093 | 0.007252 | 0.9583 | 110.0 |
| sr025 | 0.007563 | 0.007158 | 1.0000 | 42.0 |
| sr05 | 0.007559 | 0.007158 | 1.0000 | 14.6 |
| sr10 | 0.007566 | 0.007158 | 1.0000 | 4.4 |
| matched_s | 0.007581 | 0.007158 | 1.0000 | 52.6 |
| sham_s | 0.008286 | 0.007678 | 0.9583 | 110.0 |
| ungated_s | 0.007566 | 0.007158 | 1.0000 | 0.0 |
| static0 | 0.006259 | 0.005729 | nan | nan |
| tracked0 | 0.006259 | 0.005729 | 0.0000 | nan |
| sr025_0 | 0.006734 | 0.006548 | 0.8698 | 78.8 |
| sr05_0 | 0.007058 | 0.006667 | 1.0000 | 15.4 |
| sr10_0 | 0.007077 | 0.006667 | 1.0000 | 4.4 |
| matched0 | 0.006318 | 0.005865 | 0.1406 | 111.7 |
| sham0 | 0.006259 | 0.005729 | 0.0000 | nan |
| ungated0 | 0.007077 | 0.006667 | 1.0000 | 0.0 |

Stationary tax (avgMSE/static0): tracked0 1.0000, sr025_0 1.0758, sr05_0 1.1277, sr10_0 1.1306, matched0 1.0094, ungated0 1.1307.

| claim | value | bar | verdict |
|---|---|---|---|
| N2-1_drift_bites | 1.6241 | >= 1.20 | PASS |
| N2-2_gate_delay_costs | 1.0696 | >= 1.10 | FAIL |
| N2-3_sr_benefit | 0.9340 | <= 0.95 | PASS |
| N2-4_sr_opens_sooner | 0.1323 | <= 0.50 | PASS |
| N2-5_sr_dominates_matched | 0.9970 | <= 1.00 and tax_sr05 <= tax_matched+0.02 | FAIL |
| N2-6_matched_benefit | 0.9368 | <= 0.97 | PASS |
| N2-7_sr_stationary_tax | 1.1277 | <= 1.05 | FAIL |
| N2-8_matched_stationary_tax | 1.0094 | <= 1.05 | PASS |
| N2-9_sham_specificity | 1.0963 | >= 1.03 | PASS |
| N2-10_dose_trade | 0.1038 | open10<=open05<=open025 and tax10>=tax05>=tax025 | PASS |

FAILs kept: N2-2_gate_delay_costs, N2-5_sr_dominates_matched, N2-7_sr_stationary_tax

## Robustness set — seeds 84001..84128 (128 replicates): score 7/10

| arm | avgMSE | finalMSE | gate_open | open_time |
|---|---|---|---|---|
| static_s | 0.010449 | 0.013924 | nan | nan |
| oracle_s | 0.006386 | 0.005847 | nan | nan |
| tracked_s | 0.008087 | 0.007257 | 0.9388 | 107.7 |
| sr025 | 0.007561 | 0.007118 | 1.0000 | 41.2 |
| sr05 | 0.007556 | 0.007118 | 1.0000 | 15.3 |
| sr10 | 0.007564 | 0.007118 | 1.0000 | 4.3 |
| matched_s | 0.007580 | 0.007118 | 1.0000 | 53.2 |
| sham_s | 0.008281 | 0.007692 | 0.9388 | 107.7 |
| ungated_s | 0.007564 | 0.007118 | 1.0000 | 0.0 |
| static0 | 0.006254 | 0.005716 | nan | nan |
| tracked0 | 0.006254 | 0.005716 | 0.0000 | nan |
| sr025_0 | 0.006746 | 0.006500 | 0.8971 | 76.5 |
| sr05_0 | 0.007047 | 0.006594 | 1.0000 | 16.2 |
| sr10_0 | 0.007068 | 0.006594 | 1.0000 | 4.3 |
| matched0 | 0.006320 | 0.005844 | 0.1497 | 107.9 |
| sham0 | 0.006254 | 0.005716 | 0.0000 | nan |
| ungated0 | 0.007068 | 0.006594 | 1.0000 | 0.0 |

Stationary tax (avgMSE/static0): tracked0 1.0000, sr025_0 1.0787, sr05_0 1.1269, sr10_0 1.1302, matched0 1.0106, ungated0 1.1303.

| claim | value | bar | verdict |
|---|---|---|---|
| N2-1_drift_bites | 1.6364 | >= 1.20 | PASS |
| N2-2_gate_delay_costs | 1.0692 | >= 1.10 | FAIL |
| N2-3_sr_benefit | 0.9343 | <= 0.95 | PASS |
| N2-4_sr_opens_sooner | 0.1420 | <= 0.50 | PASS |
| N2-5_sr_dominates_matched | 0.9968 | <= 1.00 and tax_sr05 <= tax_matched+0.02 | FAIL |
| N2-6_matched_benefit | 0.9372 | <= 0.97 | PASS |
| N2-7_sr_stationary_tax | 1.1269 | <= 1.05 | FAIL |
| N2-8_matched_stationary_tax | 1.0106 | <= 1.05 | PASS |
| N2-9_sham_specificity | 1.0959 | >= 1.03 | PASS |
| N2-10_dose_trade | 0.1045 | open10<=open05<=open025 and tax10>=tax05>=tax025 | PASS |

FAILs kept: N2-2_gate_delay_costs, N2-5_sr_dominates_matched, N2-7_sr_stationary_tax

## Exploratory (no claims, no bars)

- primary: final-step MSE tracked_s 0.007252, sr05 0.007158, matched_s 0.007158, static_s 0.013707; gate-open frac tracked_s 0.9583, sr05 1.0000, matched_s 1.0000, sr05_0 1.0000, matched0 0.1406; sham0 tax 1.0000; diversity sr05 1.0004, assignment 1.0000.
- robustness: final-step MSE tracked_s 0.007257, sr05 0.007118, matched_s 0.007118, static_s 0.013924; gate-open frac tracked_s 0.9388, sr05 1.0000, matched_s 1.0000, sr05_0 1.0000, matched0 0.1497; sham0 tax 1.0000; diversity sr05 0.9996, assignment 1.0000.

Anything noticed in the exploratory lines is a hypothesis for a future preregistration, not a result of this one. No post-hoc claim upgrades.
