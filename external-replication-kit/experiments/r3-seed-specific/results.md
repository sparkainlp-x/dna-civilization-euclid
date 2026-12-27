<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Results — R3 closure attempt: seed-specific truth (2026-12-26)

Prereg frozen first (`prereg.md`, sha256 in `prereg.sha256`).
Classical toys only. Fresh disjoint seeds 2026130101-2026130228 /
2026131101-2026131228, 128/set. Score: **5/5 per set**, both sets
identical verdicts. Companion-break R3 FAIL (1.211, common truth)
remains in the record untouched; this is a new version, not a re-bar.

| excess (eta-matched) | primary | robustness |
|---|---|---|
| unshuffled, seed-specific truth mu_s~N(0,0.5) | 1.214 | 1.209 |
| alignment-shuffled | −0.753 | −0.754 |
| cross-run-shuffled (healer target from another seed) | **−0.575** | **−0.579** |
| label-shuffled (identity control) | 1.214 | 1.209 |
| common-truth control (mu=0), cross-run-shuffled | 1.213 | 1.211 |

Median errors (seed-specific): baseline 0.998/1.001, calibrator
0.634/0.634, healer 0.364/0.364, triad 0.069/0.069; triad cross-run
0.411/0.412, alignment 0.491/0.491.

S1–S5 PASS both sets. Law: the triad surplus is translation-invariant
(unshuffled 1.214/1.209 with or without seed-specific truth) but
pairing-sensitive exactly when truth is seed-specific: cross-run
shuffle collapses excess by ~1.79 to −0.575/−0.579, while the
common-truth control in the same code replicates the R3 pattern
(1.213/1.211). Roles carry seed-specific information; R3 failed
because the original design gave them none to carry. Structural
coupling to aligned, correctly-paired information — not generic
pooling, not labels.

Run: `python3 audit.py` (standalone, fresh seeds above) or via kit
runner `--families r3-seed-specific` (kit seed sets; not part of the
76 pinned claims, kit v2).
