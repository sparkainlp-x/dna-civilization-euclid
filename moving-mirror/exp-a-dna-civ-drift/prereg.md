<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Preregistration — Experiment A: moving-mirror self-tracking anchor
# under drifting meaning-homes (dna-civilization-euclid extension)

FROZEN BEFORE ANY EXPERIMENT CODE WAS WRITTEN OR RUN for this experiment.
Classical toy simulation ONLY. "Meaning homes", "mirror", "agents" and
"symbols" are labels/metaphors for vectors, an estimator, and coupled
nodes. No claim about nature, quantum mechanics, brains, consciousness,
genetics/DNA, culture, or any real system. Zero external replication.
Local only; nothing pushed.

## Background mechanism (from dna-civilization-euclid, read before freezing)

- V3 score 10/10 both seed sets, FAILs from V1/V2 kept, bars never moved.
- H5 plural anchors vs single attractor (alpha=0.8): diversity ratio
  plural 0.991 / 0.995 vs single 0.0014 / 0.0014 (sets A/B).
- H1 Euclid pull: alpha=0.2 was the MSE-optimal partial attraction
  (theory alpha* = 0.2 at the H1 noise level).
- The 6 meaning labels: Identity, Culture, Story, Language, Dignity,
  Memory. Labels only.
- Gap this experiment tests: in V1–V3 the plural anchor-homes were
  STATIC. Here the true homes DRIFT, so a static anchor goes stale.
  Question: can a "moving mirror" anchor that estimates each home from
  the agents' own lagged, noisy centroid reports (self-tracking, no
  access to the true home) keep up — close to an oracle that sees the
  true home, far better than the static anchor — without hurting when
  there is no drift, and does a wrongly calibrated mirror hurt?

## Design (all parameters frozen here)

Constants:
- K = 6 homes, d = 8 dims, N = 64 agents, T = 200 steps.
- alpha = 0.20 (pull of each agent copy toward its anchor),
  beta = 0.05 (weak lived-usage pull toward the TRUE drifting home;
  this is the only channel through which home motion enters the agent
  population, hence the only signal a self-tracking mirror can read),
  mutation sd = 0.05 per dim per step (as in civ()).
- Initial homes H_0 ~ N(0, 1) per dim; initial agent copies
  X_0 = H_0 + N(0, 0.3) per dim (as in civ()).
- Drift: each true home random-walks, step sd = 0.02 per dim per step
  (drift condition) or sd = 0 exactly (no-drift condition).
  Expected squared displacement per dim at T=200: 200 * 0.02^2 = 0.08.
- Mirror (tracked arm): lag L = 3 steps, report noise sd = 0.02 per
  dim added to the agent centroid, update rate gamma = 0.20,
  calibration gain G = (alpha + beta) / beta = 5. Rationale: at
  centroid equilibrium c - a = [beta / (alpha + beta)] (h - a), so a
  calibrated mirror inverts the observed centroid displacement:
  h_hat = a_{t-L} + G * (r_{t-L} - a_{t-L}), where r is the lagged
  noisy centroid report and a_{t-L} the anchor at report time.
  Then a_t = a_{t-1} + gamma * (h_hat - a_{t-1}), with the per-dim
  anchor step clipped to [-0.25, +0.25] (safeguard, all mirror arms;
  tracked-arm steps are ~0.03 sd, so the clip should essentially
  never bind there — if it binds often, that is reported, not hidden).
  The mirror never observes the true home directly.
- Danger arm (wrong calibration): identical to tracked except
  G_wrong = 10 (2x over-calibration: mirror assumes beta half its
  true value, so it over-inverts every centroid displacement and
  doubles report-noise amplification). Same lag, gamma, clip.

Arms (drift condition, all paired on common random numbers per seed:
same H_0, X_0, drift increments, mutation noise, report noise):
1. static   — anchor fixed at original home H_0.
2. tracked  — moving-mirror self-tracking anchor (above).
3. oracle   — anchor = true drifting home H_t (upper bound reference).
4. single   — one shared static attractor for all 6 meanings:
   anchor = mean_k H_0, broadcast to every symbol (diversity control,
   cf. H5 single-attractor collapse).
5. danger   — wrong-calibration mirror, G = 10 (above).

Arms (no-drift condition, drift sd = 0, same paired streams):
6. static0  — static anchor, homes do not move.
7. tracked0 — moving mirror, homes do not move (no-harm test).

Step order, t = 1..T:
  (a) H_t = H_{t-1} + drift step (sd 0.02, or 0 in no-drift arms).
  (b) X <- X + mutation + alpha * (a_{t-1} - X) + beta * (H_t - X),
      per agent copy, per symbol, anchor a per arm.
  (c) centroid c_t = mean over agents; report r_t = c_t + report
      noise (sd 0.02). Initial report r_0 from X_0 is buffered before
      the loop, with a_0 = H_0 (single arm: mean_k H_0).
  (d) mirror arms update a_t from r_{t-L} and a_{t-L} (formula above,
      clip applied); oracle a_t = H_t; static/single anchors unchanged.

Seed sets (fresh, disjoint from all dna-civilization-euclid seeds
2661xxxx/2662xxxx/2663xxxx and from each other; never reused):
- Primary:    seeds 41001..41128 inclusive (128 replicates).
- Robustness: seeds 42001..42128 inclusive (128 replicates).
Each seed is one replicate; all arms within a seed share the paired
streams above. The two sets use identical protocol and bars.

Metrics (at final step T only; aggregated as mean over seeds of the
per-seed metric; ratios are ratios of those means):
- MSE: mean over agents, symbols, dims of (X - H_T)^2, per arm.
- Diversity ratio: mean pairwise distance between the 6 symbol
  centroids divided by mean pairwise distance between the 6 true
  homes H_T (ratio of seed-means of numerator and denominator is NOT
  used; per-seed ratio, then mean over seeds).
- Assignment accuracy: fraction of agent copies (n, k) whose nearest
  true home (Euclidean, over the 6 homes) is their own symbol k.

## Claims and numeric bars (frozen; evaluated independently per set)

C1 Tracked beats static under drift:
   MSE_tracked <= 0.35 * MSE_static.
   (Analogue: static error is dominated by the stale-anchor term
   [alpha/(alpha+beta)]^2 * 0.08 = 0.64 * 0.08 = 0.051 per dim, while
   tracked error should stay near the agent-dispersion floor ~0.006
   plus a small tracking-lag term; 0.35 is a loose bar vs that ~0.15
   expectation.)
C2 Tracked is close to oracle:
   MSE_tracked <= 2.00 * MSE_oracle.
C3 Drift actually bites (sanity / non-triviality):
   MSE_static >= 3.00 * MSE_oracle.
C4 No-harm when drift = 0:
   MSE_tracked0 <= 1.35 * MSE_static0.
   (Mirror report noise is the only added error source; bar allows
   up to 35% MSE inflation, no more.)
C5 Tracked preserves plural diversity under drift:
   diversity_ratio_tracked >= 0.70.
   (Cf. static-home plural ratio 0.991/0.995 at alpha=0.8 in H5;
   here alpha=0.2 with drifting homes, bar set lower at 0.70.)
C6 Single attractor collapses diversity:
   diversity_ratio_single <= 0.40.
   (Equilibrium separation scales as beta/(alpha+beta) = 0.2 of true
   separation; bar 0.40 allows drift/noise slack. Cf. H5 single
   ratio 0.0014 at alpha=0.8 with no beta channel.)
C7 Tracked assignment accuracy:
   assignment_tracked >= 0.90.
C8 Single attractor damages assignment:
   assignment_single <= assignment_tracked - 0.15.
C9 Wrong calibration hurts:
   MSE_danger >= 1.20 * MSE_tracked.
   (2x over-inversion doubles report-noise amplification into the
   anchor and pushes the delayed feedback gain toward instability;
   bar requires at least 20% MSE damage vs the calibrated mirror.)

Score = number of C1..C9 passing, reported separately for primary
and robustness sets (X/9 each). FAILs are kept and reported as-is;
bars are never moved after seeing results; no post-hoc claim upgrades.

Kill criteria:
- K1: C1 fails in BOTH sets -> self-tracking claim retired at these
  parameters; report ratios, do not retune gamma/G/lag to rescue.
- K2: C4 fails in BOTH sets -> no-harm claim retired; a moving mirror
  that taxes a stationary world must be gated, not shipped as-is.
- K3: C9 fails in BOTH sets -> wrong-calibration danger claim retired
  at G_wrong = 10 (i.e. calibration error of 2x is benign here);
  do not escalate G_wrong post hoc to manufacture damage.

Exploratory (labelled exploratory, no claims, no bars): full per-arm
table including static/oracle/danger diversity and assignment,
static0/tracked0 diversity and assignment, clip-binding frequency in
mirror arms, and per-seed MSE spread. Anything noticed there is a
hypothesis for a future preregistration, not a result of this one.

## Limits

Classical toy only; metaphors only. beta (lived-usage pull) and the
calibration identity G = (alpha+beta)/beta are modelling assumptions
given to the mirror, not discovered facts; the danger arm probes
sensitivity to exactly that assumption. Report noise, lag, drift rate
and all bars are chosen a priori above. Zero external replication.
