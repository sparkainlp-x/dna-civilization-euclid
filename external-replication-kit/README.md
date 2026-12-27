<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# External replication kit — moving-mirror + membrane audits (2026-12-26)

If you follow a moving thing with a mirror, sometimes you see it better and
sometimes the mirror fools you — this kit lets you check, on secret dice
rolls nobody has seen, exactly where each happens.

Classical toy simulations ONLY. No claim about nature, quantum mechanics,
brains, consciousness, gravity, spacetime, genetics, or medical benefit.
"Mirror / observer / healer / holographic / DNA" are mechanism labels inside
the toys. External replication before this kit: **zero**. That is the point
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
full 63-claim kit takes ~208 s — see `DRY-RUN.md`):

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

## What is pinned

`claims.json` — 63 claims per seed set, each with its frozen bar (from the
original preregistration, never moved), source repo/folder, internally
observed value, and expected verdict. Two families reached 100% internally
(A3 12/12, E3 11/11, both seed sets). Two families are at an honest ceiling
(B3 7/12, D3 11/12) and three membrane audits keep their FAILs
(cascade/triad, equal-budget holographic 1/4, DNA locality 5/5). Ceiling and
kept FAILs are pinned as **expected to FAIL again**: if one flips to PASS on
withheld seeds, that is a finding against the ceiling claim, reported as
such — not a silent win.

Headline pinned numbers (internal, see claims.json for all 63):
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

- `claims.json` — the 63 pinned claims.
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
