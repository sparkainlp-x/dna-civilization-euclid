<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — companion break tests (frozen before code ran)

2026-12-26. Classical toy simulations ONLY. No claim about nature, brains,
consciousness, genetics, or medical benefit. Reviewer work order: three
companion falsification tests for the replication kit. FAILs kept, bars
never moved after this file.

Fresh disjoint seeds, 128/set: primary 2026128701-2026128828,
robustness 2026129701-2026129828. (Runner integration uses the kit seed
sets instead; the standalone audit uses these.)

## 1. Role-shuffled triad excess, matched eta=0.05

Base mechanism = cascade-triad `role_ablation`, variant eta_matched
(observer targeted info, calibrator eta=0.05 weight update + kappa=0.01
pull, healer kappa=0.05 pull; 60 steps, 128 agents). Prior fresh audit:
unshuffled excess 1.209/1.210.

Shuffle definitions (marginals, eta, kappas, steps, agent count identical):
- **alignment shuffle (primary):** observer's healthy target vector
  [0.5,0.5,0] coordinate-permuted per seed to [0.5,0,0.5] or [0,0.5,0.5]
  (same multiset; info now marks the biased channel healthy). Coupling
  between observer information and channel identity destroyed.
- **cross-run shuffle (literal reviewer form):** healer pulls toward the
  calibrator-corrected reading c from a *different* seed's triad run at
  the same step (pairing permuted across runs; c marginal distribution
  identical). Singles unchanged.
- **label shuffle (identity control):** role labels permuted, functions
  unchanged. Expected exactly identical excess; proves labels carry
  nothing, functions do.

Claims (both seed sets):
- R1: unshuffled excess > 0.80 (replicates ~1.209).
- R2: alignment-shuffled excess <= 0.25 AND drop vs unshuffled >= 0.75.
- R3: cross-run-shuffled excess <= 0.25 (reviewer prediction; may FAIL —
  kept if so).
- R4: label-shuffled excess equals unshuffled within 1e-9.

## 2. Budget-swap, strictly clamped

Equal-budget holo mechanism (M=32, bias 0.5, sigma 0.5, 75% destruction,
exact-count node destruction). Stored scalars counted exactly per arm,
asserted in code, not averaged: fragment/holo at B=128 and B=4096
(budget swapped between arm identities).

Claims (both seed sets, median RMSE):
- B1: holo B=4096 <= 0.12 (unequal headline replicates ~0.090).
- B2: holo B=128 >= 0.35 (flip persists under strict clamp, ~0.499).
- B3: fragment B=4096 <= 0.20 (giving fragment the big budget also
  collapses its error: budget, not arm identity, drives the flip).
- B4: exact scalar counts asserted equal within each budget tier.

## 3. Hash-mismatch

Runner must verify seed-file SHA-256 against a supplied commitment
(`--expect-sha256`) BEFORE any metric is computed, exiting nonzero with a
loud error on mismatch. Test on a dummy manifest copy with one bit
flipped; real sealed seeds never touched. Prior state noted honestly:
before this change the runner recorded the hash but did not verify it.

Claims:
- H1: bit-flipped dummy manifest + correct commitment hash -> runner
  exits nonzero, prints HASH MISMATCH, writes no report.
- H2: intact dummy manifest + its hash -> runner proceeds (fast family).
