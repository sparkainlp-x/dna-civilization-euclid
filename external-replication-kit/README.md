<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# External replication kit — moving-mirror + membrane audits (2026-12-26)

If you follow a moving thing with a mirror, sometimes you see it better and
sometimes the mirror fools you — this kit lets you check, on secret dice
rolls nobody has seen, exactly where each happens.

Classical toy simulations ONLY. No claim about nature, quantum mechanics,
brains, consciousness, gravity, spacetime, genetics, or medical benefit.
"Mirror / observer / healer / holographic / DNA" are mechanism labels inside
the toys. External replication to date: **zero** — internal dry-runs on dummy seeds do not count. That is the point
of this kit: someone else, withheld seeds, frozen bars, FAILs kept.

## Break us first (under 5 minutes)

Start with our weakest headline: the equal-budget holographic claim. It is
the fastest way to break us, and a kit that leads with its own correction
is the point.

The claim, at 75% destruction: the original **unequal**-budget holographic
arm (B=4096 stored scalars) replicates near median RMSE **0.090**, while
the best **equal**-budget arm (B=128, same stored scalars as every other
arm) lands near **0.499** — the 0.090 headline does not survive equal
budget, and we publish that beside the headline, not under it. If the
equal-budget arm does not land near 0.499 while the unequal arm replicates
near 0.090, our own correction is wrong.

Fastest check (this family only, ~2 seconds per seed set internally; the
full 76-claim kit takes a few minutes (see DRY-RUN.md timing) — see `DRY-RUN.md`):

```bash
python3 run_replication.py --seeds seeds.json --families equal-budget-holo --out break-first.json
```

Sanity check without any commitment (does NOT count as replication):

```bash
python3 run_replication.py --make-dummy-seeds dummy.json
python3 run_replication.py --seeds dummy.json --families equal-budget-holo --out dry.json
```

Read `0.75_holo_full_B128` (equal budget, expect near 0.499) and
`0.75_original_holo_B4096_UNEQUAL_ref` (expect near 0.090) in the report's
`_extra` block, both seed sets. Claims EB-C1..EB-C4 in `claims.json` pin
the frozen bars; EB-C1, EB-C2, EB-C4 are expected to FAIL again — that is
the correction holding, not a bug.

## Companion break tests (fast lane, ~5 s both sets internally)

Three reviewer-requested falsification checks, preregistered in
`experiments/companion-break/prereg.md`, results in its `results.md`
(7/8 per set, one FAIL kept):

1. **Role shuffle, matched eta=0.05.** Alignment shuffle collapses the
   triad surplus 1.210 → −0.756; cross-run shuffle does not (1.211,
   FAIL kept) because the corrected reading estimates a common truth,
   so pairing carries no seed-specific information. Surplus =
   structural coupling to aligned information, not generic pooling.
2. **Budget-swap, strictly clamped.** Exact stored-scalar counts, not
   averaged: holo B=4096 → 0.087, holo B=128 → 0.502, fragment
   B=4096 → 0.088. Budget, not arm identity, drives the 0.090 → 0.499 flip.
3. **Hash-mismatch, fail-loud.** `--expect-sha256` verifies the seeds
   file before any metric and exits nonzero on mismatch. (Before
   2026-12-26 the runner recorded the hash without verifying it;
   fixed, history kept.) `check.py` runs the flipped-bit fixture
   first, then happy path, claims schema, manifest integrity, and
   deterministic-rerun identity — a refactor cannot quietly turn
   verification back into a warning.

```bash
python3 run_replication.py --seeds seeds.json --expect-sha256 <commitment-sha256> --families companion-break --out companion.json
python3 check.py   # fail-loud + happy + claims + manifest + rerun
# CI: .github/workflows/kit-check.yml runs check.py on every push/PR
python3 experiments/companion-break/audit.py   # standalone, fresh seeds
```

## R3 closure attempt: seed-specific truth (5/5, new version)

Companion R3 failed because the original design gave roles no
seed-specific information to carry. New preregistered version
(`experiments/r3-seed-specific/`, fresh disjoint seeds): each run has
its own truth mu_s~N(0,0.5). Unshuffled excess 1.214/1.209
(translation-invariant), alignment shuffle −0.753/−0.754, cross-run
shuffle **−0.575/−0.579** (collapse), and the common-truth control in
the same code replicates the R3 pattern (1.213/1.211). 5/5 per set.
The companion R3 FAIL stays in the record; this does not re-bar it.

```bash
python3 run_replication.py --seeds seeds.json --expect-sha256 <commitment-sha256> --families r3-seed-specific --out r3.json
python3 experiments/r3-seed-specific/audit.py   # standalone, fresh seeds
```

Kit completeness audit (every family vs seed sensitivity / shuffle /
budget clamp / hash): `KIT-AUDIT.md`. Runner also enforces seed-file
schema and set1/set2 disjointness before any metric.

## What is pinned

`claims.json` — **76 claims per seed set** (kit v2: original 63 + companion-break 8 with CB-R3 expected to FAIL + r3-seed-specific 5; sealed seeds and commitment hash unchanged), each with its frozen bar (from the
original preregistration, never moved), source repo/folder, internally
observed value, and expected verdict. Families at 100% internally: A3 12/12, E3 11/11, r3-seed-specific 5/5 (both seed sets). Companion-break 7/8 with CB-R3 pinned expected-FAIL. Two families are at an honest ceiling
(B3 7/12, D3 11/12) and three membrane audits keep their FAILs
(cascade/triad, equal-budget holographic 1/4, DNA locality 5/5). Ceiling and
kept FAILs are pinned as **expected to FAIL again**: if one flips to PASS on
withheld seeds, that is a finding against the ceiling claim, reported as
such — not a silent win.

Headline pinned numbers (internal, see claims.json for all 76):
- A3: tracked/static 0.169/0.166 (bar ≤0.30), drift=0 ratio exactly 1.000,
  timid-mirror danger 1.259/1.262 (bar ≥1.20).
- E3: max gated/raw 1.005 (bar ≤1.05, 125 cells), false-symmetry acceptance
  exactly 0/4096 blocks, lag-2 retention 0.698/0.699 (bar ≥0.65).
- B ceiling: triad excess negative in every drift cell (best −0.173);
  wrong-control −0.40 margin beyond arm separation (−0.369 max).
- D ceiling: authority invariance exactly 0.0 in every cell; inversion-poison
  depth saturates (stratified depth 0.046 < 0.05 bar, FAIL kept).
- Triad excess 2.078 fresh / 2.081 robustness (2.080 in the earlier record —
  do not mix), eta-matched 1.209.
- Cascade threshold = theta lower bound a (ignition q0 0.100/0.205/0.305 for
  a = 0.1/0.2/0.3, w=0.4, grid 0.005); historical 22% was a grid artifact.
- Equal-budget holographic: 0.090 headline does not survive equal stored
  scalars (best 0.499 at 75% destruction).
- DNA locality margins: coarse +0.137 CI [0.131,0.143], fine +0.042
  CI [0.036,0.047], 192/arm; survive Bonferroni over 132 claims/set.

## Run it (one command)

Environment: Python ≥3.10, numpy (only dependency; experiment code is
stdlib+numpy). No network, no GPU.

```bash
python3 run_replication.py --seeds seeds.json --out replication-report.json
```

`seeds.json` comes from Path A or Path B in `SEED-COMMITMENT.md` — never
from seeds you picked after looking at results. Output: PASS/FAIL per claim
vs frozen bar, `matches_expected` vs the pinned verdict pattern, per-family
timing, seeds-file SHA-256, Python/numpy versions. Expected runtime: see
`DRY-RUN.md` (internal dry-run timing on dummy seeds; order of minutes on a
laptop CPU).

Sanity check without any commitment (does NOT count as replication):

```bash
python3 run_replication.py --make-dummy-seeds dummy.json
python3 run_replication.py --seeds dummy.json --out dry.json
```

## Layout

- `claims.json` — the 76 pinned claims (63 expected PASS, 13 expected FAIL).
- `SEED-COMMITMENT.md` — withheld-seed protocol, both paths, seed hash.
- `run_replication.py` — one-command runner + scorer.
- `experiments/<family>/audit.py` — vendored experiment code, verbatim from
  the source folders except: DNA-locality import path pointed at the
  vendored `euclid.py` (disclosed in-file), copyright headers added where
  missing. Bars inside the code are the frozen prereg bars.
- `REPORT-TEMPLATE.md` — fill this in, whatever the outcome.
- `DRY-RUN.md` — internal dry-run record. **Not external replication.**

## Rules that make it count

1. Commit before you run (seed hash or commitment, per SEED-COMMITMENT.md).
2. Run both seed sets, all families you claim to replicate; report every
   run, including crashes and FAILs. No seed swapping, no bar moving, no
   dropping arms.
3. A FAIL is a result. A ceiling claim passing is a result. Both get
   credited the same way in the report.
4. Code changes: if you must fix a bug to run at all, disclose the diff in
   your report; undisclosed changes void the replication claim.

Licence: AGPL-3.0-only. Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP).
