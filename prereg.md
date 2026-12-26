# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
# Preregistration — DNA-program / civilization / Euclid / Planck / qualia-symbols toy
# Frozen before code. Classical toy only.
# "DNA program" = inherited discrete symbol sequence (metaphor). No real DNA/genetics claim.
# "Civilization" = 64 coupled agent nodes. No sociology/history claim.
# "Qualia symbols" = symbol->prototype meaning labels. No consciousness/qualia claim.
# "Planck" = resolution deadband gate q. Not the Planck constant. No physics claim.
# "Eternity membrane / holographic infinity" = long-horizon stability + redundant
# distributed encoding. No eternity/infinity claim; H9 tests that eternity FAILS unpaid.
# Zero external replication. FAILs kept, bars never moved.

Seed sets A=26610000, B=26610100 (derived streams per arm).

H1 Euclid stimulus, dispersed local truth (var 1.0), obs noise sd 0.5:
   alpha=0.2 MSE < alpha=0 MSE and < alpha=1 MSE. (theory alpha*=0.2)
H2 Planck gate, sigma_obs=0.03, signal amp 0.2:
   q=0.10 null false-projection < 0.01 and signal detection > 0.99;
   q=0.30 signal detection < 0.10 (too coarse = blindness).
H3 Holographic redundancy: reconstruct 16x8 codebook from 25% of shards:
   holographic corr > 0.90 and > localized-storage corr + 0.30.
H4 Civilization stabilization: N=64 agents, K=16 symbols, d=8, T=200 gens,
   mutation sd 0.05/gen. Gated Euclid (alpha=0.10 toward shared prototypes,
   Planck deadband q=0.05 on update norm) vs mutation-only:
   cross-agent variance reduced > 50% and fidelity MSE to prototypes lower.
H5 Diversity tax: alpha=0.8 stimulus collapses mean pairwise symbol distance
   to < 0.5x of alpha=0 arm (same civilization dynamics).
H6 Program inheritance: L=128 symbols, alphabet 4, mutation p=0.01/gen, T=100.
   Majority-of-3 repair Hamming-to-ancestor < 0.5x no-repair Hamming.
H7 Trojan symbol, same Euclidean norm as honest: norm AUC in [0.40,0.60]
   and concentration (max|coord|/norm) AUC > 0.95. Norm never a gate alone.
H8 Observer: read-only state diff exactly 0.0; ungated write-back null
   variance > 1e-4; Planck-gated (q=0.10) write-back variance < 10% ungated.
H9 No unpaid eternity: T=2000 gens mutation sd 0.02, no repair:
   MSE(T=2000) > 2x MSE(T=100). With paid repair each gen MSE stays bounded
   (MSE2000 < 2x MSE100) but cumulative ledger cost at T=2000 > 10x cost at T=100.
H10 Authority: forged stimulus/program edit refused, state diff exactly 0.0,
    ledger exactly 0.0; authorized edit changes state and is ledgered.

Kill criteria:
K1 If H4 fails both sets, gated-Euclid stabilization retired for this substrate.
K2 If H9 no-repair arm does not decay, "eternity" language still banned;
   report substrate flaw, do not claim eternity.
