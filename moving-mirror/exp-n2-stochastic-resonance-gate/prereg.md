<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — Experiment N2: stochastic-resonance sub-threshold
# drift detection for the A3 drift gate (candidate c), vs matched
# deterministic threshold lowering

FROZEN BEFORE ANY N1/N2/N3 CODE WAS WRITTEN OR RUN. Classical toy
simulation ONLY; metaphors only. No claim about nature, quantum
mechanics, brains, consciousness, genetics/DNA, culture, or any real
system. Zero external replication. Bars never moved; FAILs kept.
Candidate selection rationale: see N1 prereg (a=N1, c=this, b=N3,
d=rejected with reason). Prior laws: noise helps only against a
nonlinearity/threshold and taxes linear channels; A3 stationary tax
exactly 1.000 via the latched gate is the asset noise must not spend.

## Question and analytic predictions (no simulation on N seeds)

A3's gate (disp msq = mean_d (h_hat-H_0)^2 >= 0.010, latched) opens
at t~40 under drift sd 0.02 and never stationary. Under SUB-threshold
drift sd 0.008/dim, true displacement variance reaches 0.010 only at
t~156, so the gate opens late and the anchor sits static while the
world moves. Jean's candidate (c): add noise eta to the gate
statistic, disp_sr = mean_d (h_hat+eta-H_0)^2, eta~N(0,v) redrawn
each update, so threshold crossings happen sooner (stochastic
resonance). Analytic counter-prediction, preregistered as the rival:
E[disp_sr] = disp + v, so in expectation this is exactly lowering
the threshold by v, plus jitter, plus repeated-trials false alarms
(the latch gives noise ~200 chances to cross stationary, where the
deterministic matched threshold 0.010-v gets the same mean shift with
no jitter). Detection theory says noise added to a statistic cannot
improve its ROC; the matched-threshold control is therefore the bar
noise must beat, not the unmodified gate. Both predictions are scored
below as separate claims; a split verdict is a valid, informative
outcome and will be reported as such.

Design: environment/mirror IDENTICAL to A3 except drift sd in the
small-drift condition is 0.008 (mirror still assumes q=0.02^2, gate
0.010 — the A3 design meeting a smaller world). Metric deviation,
justified here: PRIMARY metric is time-averaged MSE over t=1..200
(mean over steps, seeds; ratios of means), because "detect sooner"
is invisible to A3's final-step MSE (a gate opening at t=156 still
recovers by T=200). Final-step MSE is exploratory. Gate-open
fraction and mean opening time (among opened symbols) reported.
Eta stream: paired unit-normal per step/symbol/dim, dose = variance
v in {0.0025, 0.005 (PRIMARY), 0.010}; sham = same eta (v=0.005)
added to the anchor TARGET (wrong channel), gate statistic clean.
Matched control: gate threshold 0.005 (=0.010-0.005), no noise.

Arms (small drift sd 0.008, paired): static_s, oracle_s, tracked_s
(A3 gate), sr025, sr05 (PRIMARY), sr10, matched_s, sham_s,
ungated_s [exploratory reference].
Arms (stationary, drift 0): static0, tracked0, sr025_0, sr05_0,
sr10_0, matched0, sham0 [exploratory], ungated0 [exploratory].
Stationary tax = time-avg MSE arm0 / static0 (A3 final-step tax was
exactly 1.000; here measured on the time-average, reported exactly).

Seed sets (fresh, disjoint from all prior ranges and N1/N3):
- Primary:    seeds 83001..83128 inclusive (128 replicates).
- Robustness: seeds 84001..84128 inclusive (128 replicates).
Identical protocol and bars on both sets; scored separately.

## Claims and numeric bars (frozen; per set independently)
N2-1  Sub-threshold drift bites: avgMSE_static_s >= 1.20*avgMSE_oracle_s.
N2-2  Gate delay costs: avgMSE_tracked_s >= 1.10*avgMSE_ungated_s.
N2-3  SR benefit vs unmodified gate: avgMSE_sr05 <= 0.95*avgMSE_tracked_s.
N2-4  SR opens sooner: mean_open_time_sr05 <= 0.50*mean_open_time_tracked_s.
N2-5  SR DOMINATES matched control (joint): avgMSE_sr05 <= avgMSE_matched_s
      AND tax_sr05 <= tax_matched + 0.02. (Rival prediction: FAIL.)
N2-6  Matched threshold benefit: avgMSE_matched_s <= 0.97*avgMSE_tracked_s.
N2-7  Harm, SR stationary tax: tax_sr05 <= 1.05. (Rival prediction: FAIL,
      repeated-trials false latch spends A3's exactly-1.000 tax.)
N2-8  Harm, matched stationary tax: tax_matched <= 1.05.
N2-9  Sham specificity: avgMSE_sham_s >= 1.03*avgMSE_sr05 (wrong-channel
      noise gives no detection benefit).
N2-10 Dose trade monotone: open_time_sr10 <= open_time_sr05 <=
      open_time_sr025 (small drift) AND tax_sr10 >= tax_sr05 >= tax_sr025.
Score X/10 per set.

Kill criteria:
- K1: N2-5 passes BOTH sets -> the rival (matched-threshold dominance)
  is wrong in this loop; SR mechanism is real here and earns one
  iteration (N2b) on dose/latch design. If N2-5 fails both sets, SR
  superiority is retired for this gate; threshold lowering is the
  free move.
- K2: N2-3 fails BOTH sets -> even the weak SR claim (beats unmodified
  gate under small drift) is retired.
- K3: N2-7 fails BOTH sets -> SR as designed is not shippable ungated;
  stationary harm is part of the law, not a tuning detail.
Exploratory (no bars): final-step MSE, ungated/sham0 arms, gate-open
fractions, diversity/assignment, per-seed spread.

## Limits
Classical toy only; metaphors only. One sub-threshold drift rate
(0.008), one gate threshold, latched gate, eta redrawn per update
(quenched/fixed eta is a different design, not tested). Zero external
replication.
