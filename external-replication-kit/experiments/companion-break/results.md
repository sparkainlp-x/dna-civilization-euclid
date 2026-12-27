<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — companion break tests (2026-12-26)

Prereg frozen first (`prereg.md`). Classical toys only. Fresh disjoint
seeds 2026128701-2026128828 / 2026129701-2026129828, 128/set.
Score: **7/8 per set, R3 FAIL kept** (both sets identical verdicts).

## 1. Role-shuffled triad, matched eta=0.05

| excess | primary | robustness |
|---|---|---|
| unshuffled | 1.210 | 1.209 |
| alignment-shuffled (observer target coordinate-permuted) | −0.756 | −0.755 |
| cross-run-shuffled (healer target from another run) | 1.211 | 1.211 |
| label-shuffled (identity control) | 1.210 | 1.209 |

R1 PASS, R2 PASS (collapse, drop ~1.97), **R3 FAIL kept**: shuffling the
healer's target across runs does not collapse excess, because the
calibrator-corrected reading c estimates a common truth (≈0) in every
run — pairing carries no seed-specific information. R4 PASS (labels are
identity). Law: the 1.209 surplus is structural coupling to *aligned
information*, not generic pooling and not seed pairing; destroy the
alignment and excess goes negative.

## 2. Budget-swap, strictly clamped (exact stored scalars asserted)

Median RMSE at 75% destruction:

| arm | primary | robustness |
|---|---|---|
| fragment B=128 | 0.649 | 0.653 |
| holo B=128 | 0.502 | 0.497 |
| fragment B=4096 | 0.088 | 0.088 |
| holo B=4096 | 0.087 | 0.088 |

B1–B4 PASS both sets. Giving fragment the 4096 budget collapses its
error to the holo headline level: budget, not arm identity, drives the
0.090 → 0.499 flip. Counts exact per arm, not averaged.

## 3. Hash-mismatch

Finding, kept: before this change the runner recorded the seeds-file
SHA-256 but did **not** verify it against the commitment. Fixed:
`--expect-sha256` verifies before any metric, exits 2 with
`HASH MISMATCH`, writes no report. H1 PASS (one bit flipped in a dummy
manifest copy; real sealed seeds untouched), H2 PASS (intact dummy
proceeds). See `test_companion.py`.
