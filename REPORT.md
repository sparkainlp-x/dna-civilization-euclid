# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)

# DNA Civilization Euclid — full scientific analysis

Sparky keeps every meaning's own home so stories don't melt into one. 🦫💙

## Scope — read first

Classical toy simulation only. "DNA program" = inherited discrete symbol
sequence (metaphor, **no genetics claim**). "Civilization" = 64 coupled
agent nodes. "Qualia symbols" = symbol-to-prototype meaning labels (**no
consciousness/qualia claim**). "Planck" = resolution deadband gate q (not
the Planck constant, no physics claim). "Eternity membrane / holographic
infinity" = long-horizon stability + redundant distributed encoding.
**Zero external replication.** Every number below is from the frozen
preregistrations and `results*.json` in this repo; bars were never moved,
FAILs are kept, each version ran on fresh seeds.

## Score history

| Version | Seeds | Score | Kept FAILs |
|---|---|---|---|
| V1 (`prereg.md`, sha256 `4a1fc7bb…`) | A/B | **8/10 both** | H3 unequal storage budget; H5 wrong attractor diagnosis |
| V2 (`prereg_v2.md`, sha256 `034fb9b1…`) | 26620000/26620100 | **A 10/10, B 9/10** | H8 on B: gated/ungated ratio 0.101 vs frozen <0.10 bar at M=512 (estimator too noisy) |
| V3 (`prereg_v3.md`, sha256 `cfd5d6c5…`) | 26630000/26630100 | **10/10 both** | none new; single correction H8 ensemble M=512→4096, all bars identical |

Tests: **6/6 OK** (`python3 -m unittest discover -p 'test_*.py'`).

## Measured results (V3, sets A/B)

- **H1 Euclid stimulus interior optimum.** MSE α=0: 0.249/0.252 ·
  α=0.2: **0.200/0.201** · α=1: 1.012/1.008. Partial attraction toward
  the anchor helps; full pull destroys local truth.
- **H2 Planck gate.** q=0.10: false-projection 0.0006/0.0010, detection
  0.9997/0.9999. q=0.30: detection 0.0004/0.0003 — a gate coarser than
  the signal is blindness, not safety.
- **H3 Equal-budget holographic redundancy.** 512 stored scalars per arm,
  75% lost: holographic correlation **1.000/1.000** (noiseless shards,
  linear algebra disclosed) vs localized replication **0.809/0.871**.
  V1's H3 FAIL was an unequal-budget comparison; at equal budget,
  redundancy paid *before* loss wins.
- **H4 Civilization stabilization.** Gated Euclid cross-agent variance
  0.583→0.026 (A), 0.575→0.026 (B); fidelity MSE 0.593→0.026 /
  0.585→0.026 vs mutation-only.
- **H5 Plural anchors preserve diversity.** Diversity ratio plural
  anchors α=0.8: **0.991/0.995** vs single shared attractor
  **0.0014/0.0014**. V1's H5 FAIL misdiagnosed the cause: diversity dies
  from *one* attractor for all meanings, not from attraction itself.
- **H6 Program inheritance repair.** Majority-of-3 repair Hamming
  **0.012/0.013** vs no-repair 0.474/0.471 after 100 generations.
- **H7 Trojan symbol.** Same Euclid norm as honest: norm AUC
  0.480/0.469 (chance), concentration AUC **1.000/1.000**. Norm is blind
  to shape — a diagnostic, never a gate alone (same law as
  epsilon/seam/OES).
- **H8 Observer.** Read-only diff exactly **0.0**. Ungated write-back
  pumps the null (mean-square ≈4.9e-4); Planck-gated write-back ratio
  **0.041/0.054** of ungated at M=4096.
- **H9 No unpaid eternity.** No-repair MSE 0.040→**0.791/0.820** by
  T=2000; paid repair holds ≈0.0017 flat, but ledger cost grows
  0.357→7.306 / 0.359→7.322 (~20×, linear). **Eternity is a
  subscription, not a state.**
- **H10 Authority.** Forged edit refused, diff after forged exactly
  **0.0**; authorized edit accepted and ledgered (0.283).

## Law

Symbols stabilize when each meaning has its own anchor, attraction is
partial (α≈0.2 here), the gate abstains below resolution (q≈3σ, not
coarser than the signal), copies repair each other, redundancy is paid
before loss at equal budget, and repair is paid forever or drift wins.
Whoever sets the anchors, α, and q holds the authority; geometry never
decides.

## Honest limits

- Parameters, prototypes, mutation rates, and thresholds are by
  construction; α=0.2 and q=0.10 are this toy's optima, not universal
  constants.
- H3's perfect correlation uses noiseless shards; noisy-shard behaviour
  is untested and is the next preregistration candidate.
- No symbol birth/death, no anchor-count sweep, no loss-fraction
  frontier yet.
- Local seeds only. **Zero external replication** — an external
  withheld-seed run is the highest-value next step.
- Nothing here is evidence about DNA, genetics, brains, consciousness,
  qualia, civilization, or physics. Metaphors are labelled as metaphors.

## Next falsifiable

1. Noisy-shard holographic sweep at equal budget (does corr=1.000
   degrade gracefully?).
2. Loss-fraction frontier: at what loss does holographic stop beating
   localized replication?
3. Anchor-count vs diversity frontier (how plural is plural enough?).
4. Repair-cost vs mutation-rate scaling (is the subscription price
   linear in mutation?).
5. External withheld-seed replication by someone who is not us.

## Play it

Open `game.html` — "Sparky's Meaning Homes": steer α, flip plural vs
single attractor, storm mutations, pay repair, lose holographic shards,
and watch diversity live or melt. The game's numbers are illustrative;
the measured numbers are above and in `results_v3.json`.

Check first. Keep the break. No one left behind. 💙
