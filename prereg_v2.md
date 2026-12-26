# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# Preregistration V2 — DNA-program / civilization / Euclid / Planck toy, corrected design
# Frozen before V2 code. Classical toy only.
# "DNA program" = inherited discrete symbol sequence (metaphor). No real DNA/genetics claim.
# "Civilization" = 64 coupled agent nodes. No sociology/history claim.
# "Qualia symbols" = symbol->prototype meaning labels. No consciousness/qualia claim.
# "Planck" = resolution deadband gate q. Not the Planck constant. No physics claim.
# "Eternity membrane / holographic infinity" = long-horizon stability + redundant
# distributed encoding. No eternity/infinity claim; H9 tests that eternity FAILS unpaid.
# Zero external replication. V1 score 8/10 with H3/H5 FAILs stays untouched and kept.
# V2 corrects the two design flaws diagnosed exploratorily in V1, on FRESH seeds:
#   H3: equal total storage budget (512 stored scalars for a 128-dim codebook)
#       for holographic vs localized-replication, same 75% storage loss.
#       V1 compared unequal budgets; distributed encoding creates no information.
#   H5: plural per-symbol anchors vs ONE shared attractor for all symbols.
#       V1 predicted collapse under per-symbol pull; diagnosis: diversity dies
#       from a single attractor, not from attraction itself.
# Bars below are frozen; if a bar misses, the FAIL is kept, not moved.

Seed sets A=26620000, B=26620100 (fresh, disjoint from V1 26610000/26610100;
derived streams per arm, same offsets as V1).

H1 Euclid stimulus, dispersed local truth (var 1.0), obs noise sd 0.5:
   alpha=0.2 MSE < alpha=0 MSE and < alpha=1 MSE. (theory alpha*=0.2)
H2 Planck gate, sigma_obs=0.03, signal amp 0.2:
   q=0.10 null false-projection < 0.01 and signal detection > 0.99;
   q=0.30 signal detection < 0.10 (too coarse = blindness).
H3 Equal-budget holographic redundancy: 128-dim codebook, total stored
   scalars = 512 in BOTH arms (4x redundancy paid before loss), 75% of
   stored scalars lost at random in both arms.
   Holographic: 512 random-projection equations, keep 128, least-squares
   reconstruct. Localized: 4 full copies, a coordinate survives iff at
   least one of its 4 copies survives, else 0.
   Pass: holographic corr > 0.90 AND holographic corr > localized corr + 0.10.
   (Noiseless shards: exact recovery at 128 kept equations is linear algebra,
   disclosed; the claim tested is budget accounting, not magic.)
H4 Civilization stabilization: N=64 agents, K=16 symbols, d=8, T=200 gens,
   mutation sd 0.05/gen. Gated Euclid (alpha=0.10 toward shared per-symbol
   prototypes, Planck deadband q=0.05 on update norm) vs mutation-only:
   cross-agent variance reduced > 50% and fidelity MSE to prototypes lower.
H5 Plural anchors preserve diversity, single attractor collapses it:
   same civilization dynamics, alpha=0.8.
   Plural arm: pull toward per-symbol prototypes (16 anchors).
   Single arm: pull toward ONE shared centre for all symbols.
   Pass: plural diversity ratio vs alpha=0 arm > 0.80 AND
         single-attractor diversity ratio vs alpha=0 arm < 0.10.
H6 Program inheritance: L=128 symbols, alphabet 4, mutation p=0.01/gen, T=100.
   Majority-of-3 repair Hamming-to-ancestor < 0.5x no-repair Hamming.
H7 Trojan symbol, same Euclidean norm as honest: norm AUC in [0.40,0.60]
   and concentration (max|coord|/norm) AUC > 0.95. Norm never a gate alone.
H8 Observer: read-only state diff exactly 0.0; ungated write-back null
   mean-square > 1e-4; Planck-gated (q=0.10) write-back mean-square
   < 10% of ungated.
H9 No unpaid eternity: T=2000 gens mutation sd 0.02, no repair:
   MSE(T=2000) > 2x MSE(T=100). With paid repair each gen MSE stays bounded
   (MSE2000 < 2x MSE100) but cumulative ledger cost at T=2000 > 10x cost at T=100.
H10 Authority: forged stimulus/program edit refused, state diff exactly 0.0,
    ledger exactly 0.0; authorized edit changes state and is ledgered.

Kill criteria:
K1 If H3 fails both sets at equal budget, holographic-redundancy advantage
   retired for this substrate; redundancy accounting still reported.
K2 If H5 plural arm collapses (ratio <= 0.80) both sets, plural-anchor
   diversity claim retired; if single arm does not collapse, attractor
   diagnosis revisited. Either way FAILs kept.
K3 If H4 fails both sets, gated-Euclid stabilization retired for this substrate.
