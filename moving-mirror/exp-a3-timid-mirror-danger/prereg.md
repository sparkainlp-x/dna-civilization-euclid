<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — Experiment A3: timid-mirror danger
# (drift-rate under-calibration) for the A2 gated damped tracked anchor

FROZEN BEFORE ANY EXPERIMENT A3 CODE WAS WRITTEN OR RUN. Design choices
below come from exp-a / A2 measured results plus exact linear
steady-state (Lyapunov) analysis of the closed loop — deterministic
covariance algebra, no simulation on A3 seeds, no tuning on any seed.
Classical toy simulation ONLY. "Meaning homes", "mirror", "agents" and
"symbols" are labels/metaphors for vectors, an estimator, and coupled
nodes. No claim about nature, quantum mechanics, brains, consciousness,
genetics/DNA, culture, or any real system. Zero external replication.
Local only; nothing pushed.

## Why A3 exists: measured mechanism from A2

A2 (seeds 51001..51128 / 52001..52128) scored 11/12 on both sets.
The A2 design — damped Kalman estimator of [home, centroid], latched
per-symbol drift gate (freeze at H_0 until estimated displacement
msq >= 0.010), damped velocity extrapolation over the lag — met every
SUMMARY A2 bar with margin: tracked/oracle MSE 1.481/1.487 (bar 2.00;
exp-a legacy mirror on the same fresh seeds: 0.01594 MSE, clip-binding
0.306, replicating exp-a), drift = 0 tracked0/static0 exactly 1.000
(bar 1.35; gate opened on 0.000 of no-drift symbols and 1.000 of drift
symbols, mean opening t ~40), clip fraction 0.0001 (bar 0.01),
tracked/static 0.172/0.168, diversity 0.998/0.996, assignment 1.000.
Exploratory attribution: damping alone (ungated0) already held the
stationary tax to 1.160x; the gate removed the rest. Velocity term
helped slightly (tracked 0.009696 vs no-velocity 0.009765, exploratory).

The one FAIL was C9: 4x beta miscalibration (beta_hat = beta/4) hurt
only 1.056/1.063x (bar 1.20), following exp-a's 2x FAIL at 1.14/1.15x.
Per A2's frozen kill criterion K3, the beta wrong-calibration danger
claim is RETIRED for this mirror family at up to 4x error, and is not
escalated. Mechanism: under damping the closed loop self-corrects
beta error (an overshooting anchor pulls the centroid, reversing the
innovation), so beta is not the dangerous calibration axis. Exact
linear steady-state analysis (gate open, clip ignored, steady gain)
reproduces A2 measured MSEs closely — tracked predicted 0.009742 vs
measured 0.009696; beta/4 danger predicted ratio 1.056 vs measured
1.056/1.063; no-velocity 0.009816 vs 0.009765; ungated0 0.006611 vs
0.006665 — and shows the dangerous axis is estimator GAIN, in the
timid direction: over-responsive gain (assumed report noise 4x too
small, or assumed drift 4x too large) barely hurts under drift
(predicted ratios 0.98-1.04, faster tracking offsets noise), while
under-responsive gain lags the home and hurts. Specifically a mirror
that under-estimates the drift rate by 4x in sd (assumed home
random-walk var q_hat = q/16, assumed drift sd 0.005 vs true 0.02;
steady home gain 0.23 vs calibrated 0.87) has predicted MSE 0.012221,
ratio 1.254 vs calibrated tracked. That is the same 4x error magnitude
and the same 1.20 bar as A2's retired beta test, on the axis the
measured mechanism identifies. A3 tests exactly that scoped claim,
with every other A2 claim and bar retained unchanged on fresh seeds.
If C9 fails again, the wrong-calibration danger claim is retired for
this family in both directions tested, and the honest conclusion —
a damped gated mirror is robust to 4x calibration error on every axis
tested — is reported instead of escalating further.

## Design (all parameters frozen here; identical to A2 except danger)

Environment IDENTICAL to exp-a/A2: K = 6, d = 8, N = 64, T = 200,
alpha = 0.20, beta = 0.05, mutation sd 0.05, H_0 ~ N(0,1),
X_0 = H_0 + N(0, 0.3), drift step sd 0.02/dim (or 0 in no-drift arms),
report lag L = 3, report noise sd 0.02, anchor-step clip [-0.25, 0.25].
Step order and paired common random numbers per seed as in A2:
(a) H_t drifts; (b) X updates toward a_{t-1} and H_t; (c) centroid
report r_t buffered (r_0 before loop, a_0 = H_0, single arm mean_k H_0);
(d) mirror arms update a_t from lagged report r_{t-L}; oracle a_t = H_t.

Tracked mirror IDENTICAL to A2: per symbol/dim state [h_hat, c_hat],
init [H_0, H_0], P_0 = diag(0, 0.3^2/64); model beta_hat = 0.05,
q = 0.02^2, w = 0.05^2/64, R = 0.02^2;
F = [[1, 0], [beta_hat, 1 - alpha - beta_hat]],
Q = [[q, beta_hat q], [beta_hat q, beta_hat^2 q + w]];
predict with known anchor input a_{s-1}, update with r_s, s = t - L
(s = 0: update only); velocity v <- 0.90 v + 0.10 (h_hat_s -
h_hat_{s-1}^{post}); target = h_hat_s + 0.50 * L * v; per-symbol
latched gate: closed (anchor frozen at H_0,k, shadow filter updates)
until disp_k = mean_d (h_hat - H_0,k)^2 >= 0.010, then open forever,
a_t = a_{t-1} + clip(target - a_{t-1}, -0.25, +0.25) per open symbol.

Arms (drift condition, paired):
1. static     — anchor fixed at H_0.                    [claim]
2. tracked    — A2 mirror, calibrated.                  [claim]
3. oracle     — anchor = true H_t.                      [claim]
4. single     — shared static attractor mean_k H_0.     [claim]
5. danger     — A2 mirror with q_hat = q/16 (assumed drift sd 0.005,
                4x under-estimate; timid mirror). Same beta_hat,
                gate, velocity, clip.                   [claim, C9]
6. betadanger — A2 mirror with beta_hat = beta/4.       [exploratory:
                replication check of the retired claim]
7. legacy     — exp-a mirror (G = 5, gamma = 0.20).    [exploratory]
8. ungated    — A2 mirror, gate forced open.            [exploratory]
9. novel      — A2 mirror, velocity coefficient 0.       [exploratory]

Arms (no-drift condition, drift sd = 0, same paired streams):
10. static0  — static anchor.                           [claim]
11. tracked0 — A2 mirror.                               [claim]
12. ungated0 — A2 mirror ungated.                       [exploratory]
13. legacy0  — exp-a mirror.                            [exploratory]

Seed sets (fresh, disjoint from exp-a 41001..42128, exp-b 43001..44128,
exp-d 45001..46128, exp-e 47001..48128, A2 51001..52128,
dna-civilization-euclid 2661xxxx/2662xxxx/2663xxxx, and each other):
- Primary:    seeds 61001..61128 inclusive (128 replicates).
- Robustness: seeds 62001..62128 inclusive (128 replicates).
Identical protocol and bars on both sets; scored separately.

Metrics as in A2 (final step T; mean over seeds; ratios of means):
MSE per arm; diversity ratio (per-seed, then mean); assignment
accuracy; tracked clip fraction over attempted (gate-open) update
dims; gate open fraction per seed (fraction of 6 symbols latched by
T), mean over seeds, for tracked and tracked0.

## Claims and numeric bars (frozen; per set independently)

Every bar identical to A2; only C9's danger setting changes, as
justified above (same 4x error magnitude, same 1.20 bar).

C1  MSE_tracked <= 0.30 * MSE_static.        (A2: 0.172/0.168)
C2  MSE_tracked <= 2.00 * MSE_oracle.        (A2: 1.481/1.487)
C3  MSE_static >= 3.00 * MSE_oracle.         (sanity; A2: 8.62/8.84)
C4  MSE_tracked0 <= 1.35 * MSE_static0.      (A2: 1.000/1.000)
C5  diversity_tracked >= 0.90.               (A2: 0.998/0.996)
C6  diversity_single <= 0.40.                (A2: 0.200/0.200)
C7  assignment_tracked >= 0.95.              (A2: 1.000/1.000)
C8  assignment_single <= assignment_tracked - 0.15.
C9  Timid-mirror danger: MSE_danger >= 1.20 * MSE_tracked, danger =
    q_hat = q/16. (Lyapunov-predicted ratio 1.254. Beta-axis danger
    retired per A2 K3; betadanger is exploratory only, no bar.)
C10 clip_frac_tracked <= 0.01.               (A2: 0.0001)
C11 gate_open_frac_tracked >= 0.90.          (A2: 1.000)
C12 gate_open_frac_tracked0 <= 0.05.         (A2: 0.000)

Score X/12 per set. FAILs kept; bars never moved; no post-hoc claim
upgrades. No A4 is planned: if C9 fails, danger is retired as above;
if all pass, the family result stands at A3 with zero external
replication as the bottleneck.

Kill criteria:
- K1: C1 fails in BOTH sets -> tracked-anchor claim retired here.
- K2: C4 fails in BOTH sets -> gated no-harm claim retired.
- K3: C9 fails in BOTH sets -> wrong-calibration danger retired for
  this family on both axes tested (beta and drift-rate, 4x each);
  report robustness-to-calibration as the finding, do not escalate.
- K4: C11 or C12 fails in BOTH sets -> gate mechanism claim retired
  as designed.

Exploratory (no claims, no bars): betadanger / legacy / ungated /
novel / ungated0 / legacy0 arms, danger clip and gate fractions and
opening time, per-arm diversity/assignment, per-seed MSE spread.

## Limits

Classical toy only; metaphors only. Model parameters given to the
mirror are assumptions; C9 probes sensitivity to the drift-rate
assumption. Lyapunov predictions ignore gate transient and clip
(both measured negligible in A2: opening t ~40 of 200, clip 0.0001).
Zero external replication.
