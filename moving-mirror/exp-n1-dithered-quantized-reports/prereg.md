<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — Experiment N1: dithered probes vs quantization
# deadband in the A3 gated damped tracked anchor (candidate a)

FROZEN BEFORE ANY N1/N2/N3 CODE WAS WRITTEN OR RUN. Classical toy
simulation ONLY. "Homes", "mirror", "symbols" are labels/metaphors for
vectors and an estimator. No claim about nature, quantum mechanics,
brains, consciousness, genetics/DNA, culture, or any real system. Zero
external replication. Bars never moved after this file; FAILs kept.

## Candidate selection (noise for higher calibration, Jean's question)

Four candidates were considered. Chosen, highest value first:
(a) THIS experiment — dithered probes breaking quantization/deadband
    bias. The only candidate where injected noise has a mechanism to
    ADD calibration information: a quantizer is a nonlinearity with a
    deadband (sub-step signal changes produce no report change), and
    known subtractive dither linearizes it exactly (theory below).
(c) N2 — stochastic-resonance sub-threshold drift gate, tested against
    a matched deterministic threshold-lowering control.
(b) N3 — noise-assisted E-family confidence at K=2 (shorten the E3
    window), tested against a matched deterministic tau control.
(d) noise-annealed Kalman gain ID — NOT chosen: A3 already measured
    the gain axis (timid q_hat=q/16 hurts 1.259/1.262x); probe-based
    gain ID is a special case of (a)'s known-probe mechanism, and
    innovation-based q adaptation confounds q with R. Lower value
    than isolating (a)/(b)/(c) cleanly. Prior noise laws respected:
    noise unpins domain walls but a louder linear wave is not better
    (SNR 13.6->0.41); flash noise window T=0.06; Planck gate q~3.3
    sigma — i.e. noise helps only against a nonlinearity/threshold,
    and taxes linear channels. N1-N3 test exactly that boundary in
    mirror calibration.

## Mechanism and analytic predictions (no simulation on N seeds)

Environment IDENTICAL to exp-a/A2/A3: K=6 symbols, d=8, N=64 agents,
T=200, alpha=0.20, beta=0.05, mutation sd 0.05, H_0~N(0,1),
X_0=H_0+N(0,0.3), drift step sd 0.02/dim (0 in no-drift arms), report
lag L=3, report noise sd 0.02, anchor-step clip [-0.25,0.25], step
order and paired common random numbers as A3. Mirror IDENTICAL to A3
tracked arm (damped Kalman [home,centroid], beta_hat=0.05, q=0.02^2,
w=0.05^2/64, velocity 0.90/0.50, latched gate disp msq>=0.010),
except the report channel and the mirror's assumed report variance
R_hat below.

NEW: reports are quantized with step Delta=0.12 (=6x report-noise sd,
so the deadband binds: report noise alone, sd Delta/6, only weakly
dithers the quantizer; scope is this stress regime, not q~3.3 sigma).
Q(x)=Delta*round(x/Delta) per symbol/dim. Quantization error variance
Delta^2/12=0.0012 vs report R=0.0004. All quantized arms give the
mirror the variance-calibrated R_hat=R+Delta^2/12=0.0016 (fair: arms
differ in error STRUCTURE — deadband bias/correlation — not in
assumed variance). Clean arm: unquantized reports, R_hat=R.

Dither: known probe u~Uniform(-1,1) per step/symbol/dim (paired base
stream, dose = half-width w as a fraction of Delta, same u scaled).
Delivered report for dose w: Q(r + w*u) - w*u (subtractive: the mirror
knows the probe and subtracts it). Theory: at w=Delta/2 the error
Q(r+d)-d-r is exactly Uniform(-Delta/2,Delta/2), independent of r —
deadband bias removed, error white. At w=Delta (width 2*Delta) the
same holds (d mod Delta uniform): over-dose plateau, no tax. At
w=Delta/4 linearization is partial. Sham: w=Delta/2 in the quantizer
but the mirror subtracts the WRONG channel's probe (u rolled by one
symbol) — same marginal noise power, known-probe alignment broken.
Non-subtractive (Q(r+d), no subtraction) is exploratory only.

Arms (drift, paired): static, oracle, clean, quant (w=0),
dither025 (w=0.25Delta), dither05 (w=0.50Delta, PRIMARY),
dither10 (w=1.00Delta), sham, nonsub [exploratory],
quant_d04 / dither05_d04 [exploratory Delta=0.04=2 sigma boundary
trace, R_hat=R+0.04^2/12].
Arms (no drift): static0, quant0, dither05_0, sham0 [exploratory].
Metrics (final step T, mean over seeds, ratios of means): MSE per arm
(as A3); home-estimate MSE mean_d,k (h_hat-H_T)^2 for mirror arms;
gate-open fraction; clip fraction; diversity/assignment exploratory.

Seed sets (fresh, disjoint from exp-a 41001.., A2 51001.., A3 61001..,
exp-e 47001.., E2 67001.., E3 77001.., and N2/N3 ranges):
- Primary:    seeds 81001..81128 inclusive (128 replicates).
- Robustness: seeds 82001..82128 inclusive (128 replicates).
Identical protocol and bars on both sets; scored separately.

## Claims and numeric bars (frozen; per set independently)
N1-1  Quantization tax exists: MSE_quant >= 1.25*MSE_clean.
N1-2  Dither benefit: MSE_dither05 <= 0.90*MSE_quant.
N1-3  Partial recovery: MSE_dither05 <= 1.35*MSE_clean (quantization
      variance tax Delta^2/12 remains; dither removes bias, not var).
N1-4  Calibration: hMSE_dither05 <= 0.85*hMSE_quant.
N1-5  Sham specificity: MSE_sham >= 1.05*MSE_dither05.
N1-6  Dose: MSE_dither05 <= MSE_dither025 (full dose >= partial).
N1-7  Over-dose plateau: MSE_dither10 <= 1.05*MSE_dither05.
N1-8  Harm, stationary tax: MSE_dither05_0 <= 1.05*MSE_static0.
N1-9  Harm, gate abstains stationary: gate_open_dither05_0 <= 0.05.
N1-10 Clip tax addressed: clip_frac_dither05 <= 0.01.
Score X/10 per set.

Kill criteria:
- K1: N1-2 fails BOTH sets -> dither benefit claim retired at
  Delta=6 sigma in this closed loop (deadband bias is not the binding
  error here); do not escalate Delta to rescue.
- K2: N1-5 fails BOTH sets -> known-probe alignment is not the
  mechanism; any benefit is generic noise power, claim rescoped.
- K3: N1-8 or N1-9 fails BOTH sets -> dither is not free stationary;
  harm claim stands against shipping it ungated.
Exploratory (no bars): nonsub, Delta=0.04 arms, sham0, diversity,
assignment, gate-open times, per-seed spread. One iteration (N1b)
allowed ONLY if the mechanism is measured (N1-2 and N1-5 pass) and a
bar fails on magnitude; otherwise stop.

## Limits
Classical toy only; metaphors only. Subtractive dither requires the
mirror to know the probe realization (a designed probe channel, not
ambient noise). Delta=6 sigma stress scope. Zero external replication.
