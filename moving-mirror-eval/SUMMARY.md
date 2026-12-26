# Moving-mirror self-tracking — evaluation of all repos + transfer experiments (2026-12-26)

Classical toy simulations ONLY. No claim about nature, quantum mechanics, brains,
consciousness, gravity, spacetime, genetics, or medical benefit. Metaphors stay
metaphors. Local only, nothing pushed/published/sent. External replication: **zero**.
Old bars never moved, FAILs kept; "make 100%" below means new preregistrations on
fresh disjoint seeds.

Inventory: `INVENTORY.md` (12 repo families, priority ranks 0–11, no-go zones).
Experiments A/B/D/E below, each `prereg.md` frozen before code, two disjoint seed
sets, tests green. Candidate (c) flash-arena was ranked below these four and kept
as regression harness (V6 10/10, mirror ratio 0.43) rather than a new experiment.

## Scores

| Exp | Transfer | Score A | Score B | Tests |
|---|---|---|---|---|
| A | tracked anchor, drifting meaning-homes (dna-civilization-euclid) | 6/9 | 6/9 | 10/10 |
| B | mirror calibrator, civilization triad, eta-matched | 5/8 | 5/8 | 6/6 |
| D | tracked reference, epsilon/seam door, authority invariance | 11/12 | 11/12 | 6/6 |
| E | confidence-gated mirror, danger-lag sweep | 8/10 | 8/10 | 5/5 |
| **Total** | | **30/39** | **30/39** | 27/27 |

Identical verdicts on both seed sets in every experiment.

## Where moving mirror optimizes (measured)

- **Drifting homes (A):** tracked MSE 0.0161 vs static 0.0569 (ratio 0.283),
  diversity 0.993/0.996 preserved, assignment 1.000. Static pays 8.7× oracle.
- **Rotating field (B):** drift destroys superadditivity in every arm
  (excess −0.62 eta-matched); mirror at matched eta 0.05 raises excess to
  −0.285 (+0.334), flips observer increment −0.207 → +0.094, and beats the
  4×-rate original triad under drift (1.075 vs 0.721). In no-drift it makes
  the observer nearly redundant (increment 0.092 vs 0.844) at no harm.
- **Drifting reference (D):** tracked-authorized reference MSE 0.00132 vs
  static 0.1448 (~110×), diagnostic AUC 0.866 vs static 0.378 (stale reference
  actively misleads), near oracle 0.879 — while admission difference across
  all six arms = **0.0 exactly**. Poisoned tracking degrades the diagnostic
  (AUC 0.723, MSE 12.7×) and changes zero admissions; if the metric gated,
  poisoning would flip 14.6% of admissions. That counterfactual is the
  measured reason metrics never gate.
- **Confidence gate (E):** ungated danger replicates (MSE/raw 1.16–1.26 at
  lag 6–8, crossing raw between lag 4 and 5); gated max MSE/raw over all 65
  lag×offset cells = 1.011 (bar 1.05), confidence AUC 0.991, acceptance
  0.955 at zero mismatch → 0.009 at |m|≥8, and exactly 0.000 acceptance when
  the symmetry contract itself is false (gated = raw exactly).

## Where it hurts / does nothing (FAILs kept)

- **A C4:** ungated mirror taxes a stationary world: tracked0/static0 =
  1.86/1.88 MSE at drift=0. No-harm claim retired at these parameters (K2).
- **A C2:** tracked is 2.47× oracle MSE (bar ≤2.00) — noise/lag/clip tax;
  anchor-step clip bound on 30.6% of updates (exploratory diagnosis).
- **A C9:** wrong calibration G=10 hurts only 1.14/1.15× (bar 1.20); danger
  claim retired at that setting (K3), not escalated post hoc.
- **B M3:** rescue +0.338 < +0.40 bar — eta 0.05 weight motion + estimator
  lag cap it inside 20-step phases. Excess stays negative under drift.
- **B M5:** calibrator-alone self-tracking gain +0.004 vs +0.20 bar. Mirror
  value is in the triad, not alone; kappa 0.01 caps it regardless.
- **B M7:** "wrong" control (roll +1) beats mirror under rotation 2→0→1
  because roll+1 = next phase's correct target: anticipation beats lagged
  tracking. Control-design artifact, FAIL kept, bar not repaired.
- **D H5:** poisoning AUC degradation 0.143 < 0.15 bar (MSE effect 12.7×
  passes separately). Stolen-key trojan still admitted 0.0996 — authority-only
  admission does not save a stolen key, metric not asked to.
- **E E3:** gate retention at lag 2 = 0.449 (bar 0.65): τ=1.20σ abstains
  ~26% where ungated mirror is still good. Exploratory τ=1.35σ hypothesis
  only, fresh prereg required; τ=1.50σ breaks safety (1.083× raw).
- **E E9:** no near-miss peak in lag 0..12; ungated MSE still rising at
  lag 12 (1.34× raw). Danger zone here is lag ≥5, worsening.

## The law that emerges

**A moving mirror is a taxed tracker, not a free upgrade: it wins only where
the world actually drifts, it must be confidence-gated to avoid taxing a
stationary world or a false symmetry, its reports must be authorized or it
becomes a poisoning channel, and it must never hold authority — admission
stays key/consent, the mirror only advises.** Static references under drift
are worse than no reference (D AUC 0.378, E static 1.26× raw, A static 8.7×
oracle). Anticipation (pre-positioning) beats lagged tracking when the drift
pattern is predictable (B M7). Rate is not information: matched-eta tracking
beat 4× rate (B M6).

## Repo-family priority (from INVENTORY.md)

1. Epsilon/door/seam — signed tracked template, diagnostic/quarantine only.
2. Civilization/DNA/Euclid — tracked centre; never track meaning labels.
3. Noise Observatory — shadow moving baseline, observer diff stays 0.0.
4. Infinity/avatar — drift-following template under rotating calibration;
   threshold 0.60 and HOLD untouched.
5. Flash arena — regression harness for lag/wrong-calibration guards.
No-go: authority gates, static truth, CHSH/SETIE saturation, observer
channel, unprotectable secrets, unavoidable lag, commercial/cultural calls.

## Ranked next falsifiable steps ("make 100%" = new prereg, fresh seeds)

1. **External replication, withheld seeds, someone else** — still zero;
   bottleneck for every family.
2. **E2:** τ=1.35σ confidence gate, estimated-σ, endogenous-lag tracker;
   bars: no-harm ≤1.05 all cells AND lag-2 retention ≥0.65.
3. **A2:** velocity-aware/damped mirror + drift≈0 gate (from E); bars:
   tracked ≤2.00× oracle AND drift=0 ratio ≤1.35.
4. **B2:** anticipation arm + corrected wrong control (roll against rotation
   / per-seed permutation / reversed rotation); actuation kappa/horizon
   sweep for the M3/M5 caps.
5. **D2:** poison-share sweep (where does diagnostic AUC cross static?),
   nonlinear drift, report-pool capture fraction; authority invariance must
   stay exactly 0.0 in every cell.
6. Noise Observatory shadow baseline + Infinity template refresh per
   inventory ranks 3–4, each preregistered, HOLDs respected.
7. Projection λ=0.25 rerun and cascade network-local adoption (carried from
   Dec 26 membrane audits, unchanged).

## Files

- `INVENTORY.md`
- `exp-a-dna-civ-drift/` prereg.md(+sha256) audit.py test_audit.py results.md/json
- `exp-b-triad-mirror/` prereg.md(+sha256) audit.py test_audit.py results.md/json
- `exp-d-epsilon-tracked-ref/` prereg.md audit.py test_audit.py results.md/json
- `exp-e-confidence-gated-mirror/` prereg.md(+sha256) audit.py test_audit.py results.md/json
