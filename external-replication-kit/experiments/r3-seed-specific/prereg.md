<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — R3 closure attempt: seed-specific truth (frozen before code ran)

2026-12-26. Classical toy simulations ONLY. No claim about nature, brains,
consciousness, genetics, or medical benefit. FAILs kept, bars never moved
after this file. This is a NEW version; companion-break R3 FAIL (cross-run
shuffle excess 1.211, common truth) stays in the record untouched.

Question: companion-break R3 failed because the calibrator-corrected
reading c estimates a common truth (~0) in every run, so pairing carries
no seed-specific information. If each run has its OWN truth, cross-run
pairing should destroy the surplus if roles carry seed-specific info.

Mechanism: identical to companion-break triad (eta_matched, eta=0.05,
kappa calibrator 0.01 / healer 0.05, 60 steps, 128 agents, sigma=0.03,
bias channel +1, healthy [0.5,0.5,0]), except per-seed truth
mu_s ~ N(0, 0.5): agents start at mu_s+1, healthy channels read mu_s,
biased channel reads mu_s+1, error = median|x - mu_s|. Same mu_s across
all conditions of a seed. Marginals/eta/kappas/steps/budget identical
across shuffles.

Fresh disjoint seeds, 128/set: primary 2026130101-2026130228,
robustness 2026131101-2026131228.

Claims (both seed sets):
- S1: unshuffled excess > 0.80 (surplus replicates under seed-specific truth).
- S2: alignment shuffle (healthy coordinate-permuted) excess <= 0.25
  AND drop vs unshuffled >= 0.75.
- S3: cross-run shuffle (healer target c from a different seed's triad,
  deranged pairing) excess <= 0.25 AND drop vs unshuffled >= 0.75.
  This is the R3 closure test.
- S4: label shuffle identity within 1e-9.
- S5: common-truth control (mu=0 for all seeds, same code/seeds):
  cross-run excess > 0.80 — R3 FAIL pattern replicates when truth is
  shared, proving seed-specificity is the operative variable, not code drift.

Score target 5/5 per set. If S3 fails, honest ceiling + law, no re-bar.
