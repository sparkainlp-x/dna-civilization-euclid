<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — Experiment N1: dithered probes vs quantization deadband

Classical toy simulation ONLY; metaphors only; no nature/quantum/brain/consciousness claim. Zero external replication.
Preregistration frozen before code: `prereg.md` sha256 `2e95d2d51d12d93db9067d54ee3f9e5adaa60c0a900a70ce1d36aa19096a6160`. Bars never moved; FAILs kept. Delta=0.12 (6x report sd), subtractive known-probe dither, R_hat variance-calibrated for all quantized arms.

## Primary set — seeds 81001..81128 (128 replicates): score 10/10

| arm | MSE | h_mse | gate_open | clip |
|---|---|---|---|---|
| static | 0.056711 | nan | nan | nan |
| oracle | 0.006524 | nan | nan | nan |
| clean | 0.009785 | 0.004737 | 1.0000 | 0.0001 |
| quant | 0.012272 | 0.008685 | 1.0000 | 0.0000 |
| dither025 | 0.011464 | 0.007425 | 1.0000 | 0.0000 |
| dither05 | 0.010947 | 0.006556 | 1.0000 | 0.0001 |
| dither10 | 0.010932 | 0.006507 | 1.0000 | 0.0001 |
| sham | 0.012297 | 0.009214 | 1.0000 | 0.0001 |
| nonsub | 0.011587 | 0.007889 | 1.0000 | 0.0001 |
| quant_d04 | 0.009939 | 0.004949 | 1.0000 | 0.0001 |
| dither05_d04 | 0.009942 | 0.004990 | 1.0000 | 0.0001 |
| static0 | 0.005717 | nan | nan | nan |
| quant0 | 0.006650 | 0.002240 | 0.8711 | 0.0000 |
| dither05_0 | 0.005725 | 0.002386 | 0.0078 | 0.0000 |
| sham0 | 0.008238 | 0.004867 | 0.9479 | 0.0001 |

| claim | value | bar | verdict |
|---|---|---|---|
| N1-1_quant_tax | 1.2542 | >= 1.25 | PASS |
| N1-2_dither_benefit | 0.8920 | <= 0.90 | PASS |
| N1-3_partial_recovery | 1.1188 | <= 1.35 | PASS |
| N1-4_calibration_hmse | 0.7549 | <= 0.85 | PASS |
| N1-5_sham_specificity | 1.1233 | >= 1.05 | PASS |
| N1-6_dose | 0.9549 | <= 1.00 | PASS |
| N1-7_overdose_plateau | 0.9986 | <= 1.05 | PASS |
| N1-8_stationary_tax | 1.0014 | <= 1.05 | PASS |
| N1-9_gate_abstains | 0.0078 | <= 0.05 | PASS |
| N1-10_clip | 0.0001 | <= 0.01 | PASS |

FAILs kept: none

## Robustness set — seeds 82001..82128 (128 replicates): score 10/10

| arm | MSE | h_mse | gate_open | clip |
|---|---|---|---|---|
| static | 0.058113 | nan | nan | nan |
| oracle | 0.006526 | nan | nan | nan |
| clean | 0.009807 | 0.004896 | 1.0000 | 0.0001 |
| quant | 0.012361 | 0.008894 | 1.0000 | 0.0000 |
| dither025 | 0.011362 | 0.007461 | 1.0000 | 0.0001 |
| dither05 | 0.010840 | 0.006537 | 1.0000 | 0.0001 |
| dither10 | 0.010905 | 0.006709 | 1.0000 | 0.0001 |
| sham | 0.012385 | 0.009530 | 1.0000 | 0.0001 |
| nonsub | 0.011638 | 0.008143 | 1.0000 | 0.0001 |
| quant_d04 | 0.009962 | 0.005139 | 1.0000 | 0.0001 |
| dither05_d04 | 0.009945 | 0.005112 | 1.0000 | 0.0001 |
| static0 | 0.005699 | nan | nan | nan |
| quant0 | 0.006625 | 0.002266 | 0.8633 | 0.0000 |
| dither05_0 | 0.005702 | 0.002406 | 0.0026 | 0.0000 |
| sham0 | 0.008355 | 0.005151 | 0.9323 | 0.0001 |

| claim | value | bar | verdict |
|---|---|---|---|
| N1-1_quant_tax | 1.2604 | >= 1.25 | PASS |
| N1-2_dither_benefit | 0.8770 | <= 0.90 | PASS |
| N1-3_partial_recovery | 1.1053 | <= 1.35 | PASS |
| N1-4_calibration_hmse | 0.7350 | <= 0.85 | PASS |
| N1-5_sham_specificity | 1.1426 | >= 1.05 | PASS |
| N1-6_dose | 0.9541 | <= 1.00 | PASS |
| N1-7_overdose_plateau | 1.0060 | <= 1.05 | PASS |
| N1-8_stationary_tax | 1.0005 | <= 1.05 | PASS |
| N1-9_gate_abstains | 0.0026 | <= 0.05 | PASS |
| N1-10_clip | 0.0001 | <= 0.01 | PASS |

FAILs kept: none

## Exploratory (no claims, no bars)

- primary: nonsub MSE 0.011587 (nonsub/dither05 1.058); Delta=0.04 quant 0.009939 vs dither05_d04 0.009942 (ratio 1.000) vs clean 0.009785; sham0/static0 1.4412, quant0/static0 1.1633, dither05_0/static0 1.0014; gate-open times quant 36.5, dither05 43.9; diversity dither05 0.9969, assignment 1.0000.
- robustness: nonsub MSE 0.011638 (nonsub/dither05 1.074); Delta=0.04 quant 0.009962 vs dither05_d04 0.009945 (ratio 0.998) vs clean 0.009807; sham0/static0 1.4661, quant0/static0 1.1625, dither05_0/static0 1.0005; gate-open times quant 36.7, dither05 43.1; diversity dither05 0.9965, assignment 1.0000.

Anything noticed in the exploratory lines is a hypothesis for a future preregistration, not a result of this one. No post-hoc claim upgrades.
