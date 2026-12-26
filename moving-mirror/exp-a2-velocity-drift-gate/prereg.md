<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — Experiment A2: velocity-aware damped tracked anchor
# with drift gate, under drifting meaning-homes (dna-civilization-euclid family)

FROZEN BEFORE ANY EXPERIMENT A2 CODE WAS WRITTEN OR RUN. Parameters below
were chosen from the exp-a measured results plus analytic (closed-form /
steady-state) reasoning only; no simulation on A2 seeds, and no parameter
tuning on any seed, preceded this freeze.
Classical toy simulation ONLY. "Meaning homes", "mirror", "agents" and
"symbols" are labels/metaphors for vectors, an estimator, and coupled
nodes. No claim about nature, quantum mechanics, brains, consciousness,
genetics/DNA, culture, or any real system. Zero external replication.
Local only; nothing pushed.

## Background: exp-a result and the mechanism this design addresses

Exp-a (seeds 41001..41128 / 42001..42128) scored 6/9 on both sets:
tracked MSE 0.0161 vs static 0.0569 (0.283x), diversity 0.993/0.996,
assignment 1.000. FAILs kept, bars never moved:
- C2 tracked 2.47x oracle MSE (bar <= 2.00); anchor-step clip bound on
  30.6% of updates.
- C4 stationary tax tracked0/static0 = 1.86/1.88 at drift = 0 (bar 1.35).
- C9 wrong calibration G = 10 (2x) hurt only 1.14/1.15x (bar 1.20).

Diagnosis (analytic): the exp-a mirror inverts a lagged report against
the lagged anchor, h_hat = a_{t-L} + G (r_{t-L} - a_{t-L}) with G = 5,
i.e. h_hat = 5 r_{t-L} - 4 a_{t-L}, then steps gamma = 0.20 toward it.
The -4 a_{t-L} delayed-feedback term, acting through the centroid's own
lag, is oscillatory and amplifies report noise (sd 0.02, amplified x5 by
the inversion) far beyond the steady-state Kalman level for this system:
an optimal filter observing the home through the centroid equilibrium
(r - 0.8 a)/0.2 with effective noise var ~0.012 against home random-walk
var q = 0.0004/step has steady gain ~sqrt(q/R) ~ 0.18 and home-estimate
error var ~0.002, i.e. anchor-error contribution to agent MSE
~0.64 * 0.002 ~ 0.0013 on top of the oracle floor 0.0065, for an
expected tracked/oracle ratio ~1.2, not 2.47. The 30.6% clip-binding
rate is the signature of that oscillation, not of genuine home motion
(home step sd is 0.02/dim). Likewise the drift = 0 tax (1.86x) is
mostly oscillation noise injected into a stationary world; a damped
estimator alone predicts a tax of only ~1.1x, and a drift gate that
abstains (freezes the anchor) until drift is actually evidenced — the
confidence-gate idea measured in exp-e, where gated = raw exactly when
the contract was false — should bring it to ~1.00x.

## Design (all parameters frozen here)

Environment IDENTICAL to exp-a (same world, only the mirror changes):
- K = 6 homes, d = 8 dims, N = 64 agents, T = 200 steps.
- alpha = 0.20 (pull of each agent copy toward its anchor),
  beta = 0.05 (weak lived-usage pull toward the TRUE drifting home;
  the only channel through which home motion enters the population),
  mutation sd = 0.05 per dim per step.
- Initial homes H_0 ~ N(0, 1) per dim; initial agent copies
  X_0 = H_0 + N(0, 0.3) per dim.
- Drift: each true home random-walks, step sd = 0.02 per dim per step
  (drift condition) or sd = 0 exactly (no-drift condition).
- Report: lag L = 3 steps, report noise sd = 0.02 per dim added to the
  agent centroid. Anchor-step clip [-0.25, +0.25] per dim, same as exp-a.
- Step order t = 1..T, paired common random numbers per seed across all
  arms (same H_0, X_0, drift increments, mutation noise, report noise):
  (a) H_t = H_{t-1} + drift step (sd 0.02, or 0 in no-drift arms).
  (b) X <- X + mutation + alpha (a_{t-1} - X) + beta (H_t - X).
  (c) centroid c_t = mean over agents; report r_t = c_t + report noise.
      Initial report r_0 from X_0 buffered before the loop, a_0 = H_0
      (single arm: mean_k H_0).
  (d) mirror arms update a_t from the lagged report r_{t-L} (below);
      oracle a_t = H_t; static/single anchors unchanged.

New mirror (tracked arm): damped state estimator + drift gate +
damped velocity extrapolation. Per symbol and dim independently, state
m = [h_hat, c_hat] (home estimate, centroid estimate), init
h_hat = H_0, c_hat = H_0, covariance P_0 = diag(0, 0.3^2/64)
(the anchor starts at the true home, so home uncertainty starts at 0;
centroid-of-64 initial variance is 0.09/64). The mirror's model uses
beta_hat (calibration; = beta = 0.05 in the tracked arm):
- Transition (s-1 -> s), with known anchor input a_{s-1}:
    h_pred = h_hat
    c_pred = beta_hat * h_hat + (1 - alpha - beta_hat) * c_hat
             + alpha * a_{s-1}
  F = [[1, 0], [beta_hat, 1 - alpha - beta_hat]]
  Q = [[q, beta_hat q], [beta_hat q, beta_hat^2 q + w]],
  q = 0.02^2 = 0.0004 (assumed home random-walk var/step),
  w = 0.05^2/64 (centroid mutation-mean var/step).
- Update with lagged report r_s, s = t - L (for s = 0, update the
  initial state with r_0, no prediction step; for s >= 1 predict then
  update). Observation r_s = c_s + noise, R = 0.02^2 = 0.0004.
  Standard Kalman equations: S = P_cc + R, gain = [P_hc, P_cc]/S,
  m += gain (r_s - c_pred), P <- P - outer(gain, P[1, :]).
  P is deterministic (same for every symbol/dim/seed within an arm).
  The mirror never observes the true home directly.
- Velocity: v init 0; after each filter update at s >= 1,
  v <- 0.90 v + 0.10 (h_hat_s - h_hat_{s-1}^{post}).
  Anchor target = h_hat_s + 0.50 * L * v (damped extrapolation over
  the report lag; damping factor 0.50 frozen here). No claim is made
  that the velocity term helps under random-walk drift (future
  increments are uncorrelated with past ones); it is included damped
  and bounded, and its effect is measured by an exploratory ablation.
- Drift gate (per symbol, latched): disp_k = mean over dims of
  (h_hat_{s,k} - H_0,k)^2, evaluated after each filter update.
  Gate for symbol k starts CLOSED (anchor frozen at H_0,k, shadow
  filter still updates) and latches OPEN forever the first time
  disp_k >= 0.010 (estimated displacement sd 0.10/dim). While open,
  a_t = a_{t-1} + clip(target - a_{t-1}, -0.25, +0.25) per dim
  (damping lives in the estimator gain; no extra gamma). While closed,
  a_t = a_{t-1} exactly (abstain).
  Threshold rationale (analytic): at drift = 0 the home-estimate error
  var/dim is <= ~0.0015 steady-state, so disp_k (mean of 8 squared
  dims) has mean <= 0.0015 and 0.010 is ~7x that mean (chi-square-8
  tail negligible even over 200 checks x 6 symbols); under drift
  E[disp_k] ~ s * 0.0004, crossing 0.010 around s ~ 25, and by T = 200
  E[disp_k] ~ 0.08, so latching by T is near-certain per symbol, while
  a symbol whose home genuinely stays near H_0 correctly stays frozen.

Arms (drift condition, paired):
1. static   — anchor fixed at H_0.                    [claim arm]
2. tracked  — new mirror above, beta_hat = 0.05.      [claim arm]
3. oracle   — anchor = true H_t.                      [claim arm]
4. single   — one shared static attractor mean_k H_0. [claim arm]
5. danger   — new mirror with beta_hat = beta/4 = 0.0125 (4x
              under-estimate of the lived-usage pull; steady-state
              inversion gain equivalent (alpha+beta_hat)/beta_hat = 17
              vs calibrated 5). Same gate, velocity, clip. [claim arm]
6. legacy   — exp-a mirror exactly (G = 5, gamma = 0.20, lag 3,
              clip 0.25, no gate).                    [exploratory]
7. ungated  — new mirror, gate forced open from t = 0.[exploratory]
8. novel    — new mirror, velocity coefficient 0.     [exploratory]

Arms (no-drift condition, drift sd = 0, same paired streams):
9.  static0  — static anchor, homes do not move.      [claim arm]
10. tracked0 — new mirror, homes do not move.         [claim arm]
11. ungated0 — new mirror ungated, no drift.          [exploratory]
12. legacy0  — exp-a mirror, no drift.                [exploratory]

Wrong-calibration claim, scoped honestly: the exp-a 2x claim
(G = 10 hurts >= 1.20x) FAILED at 1.14/1.15x and is RETIRED; it is not
retested here and not silently dropped. A2 tests the distinct, scoped
claim that a 4x calibration error (beta_hat = beta/4) hurts the new
damped mirror by >= 1.20x (C9). If C9 fails, the wrong-calibration
danger claim is retired for this mirror family at up to 4x error —
i.e. damping may make calibration error benign, which would itself be
the measured finding — and it will not be escalated post hoc.

Seed sets (fresh, disjoint from exp-a 41001..42128, exp-b 43001..44128,
exp-d 45001..46128, exp-e 47001..48128, dna-civilization-euclid
2661xxxx/2662xxxx/2663xxxx, and each other; never reused):
- Primary:    seeds 51001..51128 inclusive (128 replicates).
- Robustness: seeds 52001..52128 inclusive (128 replicates).
Identical protocol and bars on both sets; scored separately.

Metrics (final step T only; mean over seeds of per-seed metric; ratios
are ratios of those means, as in exp-a):
- MSE: mean over agents, symbols, dims of (X - H_T)^2, per arm.
- Diversity ratio: mean pairwise distance between the 6 symbol
  centroids / mean pairwise distance between the 6 true homes H_T
  (per-seed ratio, then mean over seeds).
- Assignment accuracy: fraction of copies (n, k) whose nearest true
  home is their own symbol k.
- Clip fraction (tracked): fraction of attempted anchor-update dims
  (gate open, t >= L) whose unclipped step exceeded 0.25 in magnitude.
  (Legacy clip fraction: over all its update dims, as in exp-a.)
- Gate open fraction: per seed, fraction of the 6 symbols latched open
  by T; mean over seeds. Reported for tracked (drift) and tracked0.

## Claims and numeric bars (frozen; per set independently)

Bars are at least as demanding as exp-a / the SUMMARY A2 proposal
(tracked <= 2.00x oracle AND drift = 0 ratio <= 1.35, retain exp-a
wins); C1, C5, C7 are tightened relative to exp-a, C10-C12 are new
mechanism claims. Expected values from the analytic section above.

C1  Tracked beats static under drift: MSE_tracked <= 0.30 * MSE_static.
    (Exp-a bar 0.35, measured 0.283; expected here ~0.14.)
C2  Tracked close to oracle: MSE_tracked <= 2.00 * MSE_oracle.
    (Exp-a FAIL 2.47; expected ~1.2.)
C3  Drift bites (sanity): MSE_static >= 3.00 * MSE_oracle.
C4  No-harm at drift = 0: MSE_tracked0 <= 1.35 * MSE_static0.
    (Exp-a FAIL 1.86; expected ~1.00 if the gate abstains.)
C5  Diversity preserved: diversity_tracked >= 0.90. (Exp-a bar 0.70,
    measured 0.993.)
C6  Single attractor collapses diversity: diversity_single <= 0.40.
C7  Assignment: assignment_tracked >= 0.95. (Exp-a bar 0.90, meas. 1.000.)
C8  Single damages assignment: assignment_single <= assignment_tracked - 0.15.
C9  Severe (4x) wrong calibration hurts: MSE_danger >= 1.20 * MSE_tracked.
    (2x claim retired, see above; same 1.20 bar, scoped to 4x.)
C10 Clip tax addressed: clip_frac_tracked <= 0.01. (Exp-a: 0.306.)
C11 Gate opens under drift: gate_open_frac_tracked >= 0.90.
C12 Gate abstains without drift: gate_open_frac_tracked0 <= 0.05.

Score = number of C1..C12 passing, per set (X/12 each). FAILs kept;
bars never moved after seeing results; no post-hoc claim upgrades.
A further version (A3) is justified only by a measured mechanism in
A2's results, under its own fresh preregistration and fresh seeds;
if A2 shows an honest ceiling, that ceiling is reported with evidence
instead of chasing PASS by weakening bars.

Kill criteria:
- K1: C1 fails in BOTH sets -> tracked-anchor claim retired at these
  parameters; do not retune gate/gains to rescue.
- K2: C4 fails in BOTH sets -> gated no-harm claim retired; the gate
  as designed does not protect a stationary world.
- K3: C9 fails in BOTH sets -> wrong-calibration danger claim retired
  for this mirror family at up to 4x error; do not escalate further.
- K4: C11 or C12 fails in BOTH sets -> gate mechanism claim retired
  as designed (threshold/latch wrong), whatever C2/C4 say.

Exploratory (labelled exploratory, no claims, no bars): legacy /
ungated / novel / ungated0 / legacy0 arms (mechanism attribution:
damping vs gate vs velocity), danger clip and gate fractions, mean
gate opening time, per-arm diversity/assignment table, per-seed MSE
spread. Anything noticed there is a hypothesis for a future
preregistration, not a result of this one.

## Limits

Classical toy only; metaphors only. alpha, beta, report noise, lag,
drift rate and the filter's model of them are assumptions given to the
mirror (the danger arm probes sensitivity to the beta assumption);
the gate threshold and velocity damping are chosen a priori above.
Zero external replication.
