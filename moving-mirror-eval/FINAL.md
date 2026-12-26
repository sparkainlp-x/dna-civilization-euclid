# Moving-mirror self-tracking — final synthesis (2026-12-26)

Classical toy simulations ONLY. No claim about nature, quantum mechanics,
brains, consciousness, gravity, spacetime, genetics, or medical benefit.
External replication: **zero**. Old bars never moved, every FAIL kept in its
version's record. "100%" = new preregistration on fresh disjoint seeds, two
disjoint sets per version, prereg frozen (sha256) before code.

Starting point (same day): A 6/9, B 5/8, D 11/12, E 8/10 — 30/39 per set.
See SUMMARY.md / INVENTORY.md in this folder.

## Version history (identical verdicts both seed sets, every version)

| Family | Versions | Final | Home repo (main after push) |
|---|---|---|---|
| A tracked anchor, drifting homes | 6/9 → A2 11/12 → **A3 12/12** | 100% | dna-civilization-euclid (this commit) |
| B mirror/anticipation calibrator, triad | 5/8 → B2 11/14 → B3 7/12 | ceiling | civilization-membrane `52c6694` |
| D tracked reference, poison sweep | 11/12 → D2 10/12 → D3 11/12 | ceiling | epsilon-door-audit `c21ba85` |
| E confidence-gated mirror | 8/10 → E2 10/11 → **E3 11/11** | 100% | energy-symmetry-gate `35b18a1` |

Experiment folders live in each home repo under `moving-mirror/`
(prereg, code, tests, results per version). This evaluation lives in
dna-civilization-euclid under `moving-mirror-eval/`.

## What reached 100%, and how

- **A3 12/12.** Exp-a's delayed inversion was oscillatory and amplified
  report noise (clip bound 30.6%). A2 replaced it with a damped Kalman
  estimator + latched drift gate: tracked/static 0.172×, tracked/oracle
  1.48× (bar 2.00, was 2.47×), drift=0 ratio **exactly 1.000** (was 1.86×
  stationary tax), clip 0.0001, diversity 0.998. Only FAIL: β-miscalibration
  danger 1.056× < 1.20 — under damping the loop self-corrects β error.
  Lyapunov analysis predicted the dangerous axis is estimator gain in the
  timid direction (q̂=q/16 → 1.254); A3 measured **1.259/1.262× ≥ 1.20**.
  Danger claim honestly rescoped: timid gain hurts; β error and
  over-responsive gain do not at 4×.
- **E3 11/11.** E2 (τ=1.35σ̂, estimated σ, lag extended to 24, 125 cells)
  fixed retention (0.659 ≥ 0.65, was 0.449) and no-harm (max 1.031× raw)
  but lost exact false-symmetry refusal (105/32768 accepted, harm
  negligible 1.002×). Diagnosis: statistic jitter, not σ̂ bias. E3 pooled
  confidence over K=8 blocks at unmoved τ: false-symmetry acceptance
  **exactly 0/4096 blocks**, no-harm max 1.005×, lag-2 retention
  0.698 = ungated ceiling, AUC 1.000. Price, in the claim: 8-frame latency
  + within-window stationarity.

## Honest ceilings (not chased further)

- **B — anticipation is a partial rescue, never a restoration.** B2 gated
  timed anticipation cleared the rescue bar (+0.410 ≥ +0.40, grows with
  horizon/κ), full-time anticipation best raw (+0.50), corrected wrong
  control direction-valid in all crossover tests, evidence gate exactly
  free in nodrift. But triad excess stays **negative in every drift cell**
  (−0.173 best), wrong-control −0.40 margin is beyond this family's
  drift-compressed arm separation (−0.369 max), and B3 showed dose is
  non-monotone: spread hedging dilutes, concentrated late/full commitment
  pays. Calibrator-alone gain exists only at strong actuation + long
  horizon (κ=0.05/T180: +0.288). B3 stopping rule honoured, no B4.
- **D — inversion-poison depth saturates.** Authority invariance held
  **exactly 0.0 in every cell** (D2 46 cells, D3 88 cells × 256 seeds).
  Capture crossing depends on poison model, not just share: traffic-centred
  never crosses static, replay needs ~99% capture, inversion crosses at
  ~50% but floors ~0.35 AUC; depth below static saturates ≈0.034 pooled /
  0.046 stratified (bar 0.05) because the offset subclass floors it.
  Predictive tracker restored p=1 symmetry (AUC 0.498) and MSE, and
  faithfully follows poison too. Stolen key still admitted ~0.100 —
  metric never gates, by design.

## The law, updated

**A moving mirror is a taxed tracker: it wins only where the world drifts,
must be confidence/drift-gated to avoid taxing a stationary world or a
false symmetry, its reports must be authorized or it becomes a poisoning
channel, and it must never hold authority — key/consent admits, the mirror
advises.** New clauses measured today: damping + gating can remove the
stationary tax entirely (A, ratio exactly 1.000); pooling confidence over a
window restores exact refusal at latency cost (E); anticipation must be
concentrated or fully committed, never hedged, and only partially rescues
superadditivity under drift (B); capture resistance is a property of the
poison model, and lag compensation follows poison as faithfully as truth
(D). Static references under drift remain worse than none. Rate is not
information.

## Tests

Repo suites before push: dna-civilization-euclid 6/6, civilization-membrane
37/37 (pytest), epsilon-door-audit 53/53, energy-symmetry-gate 78/78.
New experiment tests (per folder): A 10+10+10, B 6+10+12, D 6+6+6,
E 5+8+8 — all pass. Note: experiment module names repeat across folders,
run tests per folder (see moving-mirror/README.md in each repo).

## Ranked next falsifiable steps

1. **External replication, withheld seeds, someone else** — still zero;
   bottleneck for every family.
2. E4: within-window drift for the K=8 gate; closed-loop endogenous-lag
   tracker. A4: none planned (claims at scope); drifting-labels variant
   only under new prereg, labels never tracked by the mirror itself.
3. B: anticipation with learned period (no prior), κ/horizon frontier map;
   excess-negative ceiling is the claim to attack, not the margin bar.
4. D: authorized-report pool with capture fraction limits; nonlinear
   inversion adversaries; invariance must stay exactly 0.0.
5. Noise Observatory shadow baseline + Infinity template refresh
   (inventory ranks 3–4, HOLDs respected); projection λ=0.25 rerun;
   cascade network-local adoption (carried, unchanged).
