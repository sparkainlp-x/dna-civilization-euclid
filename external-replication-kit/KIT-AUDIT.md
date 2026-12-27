<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Kit completeness audit (2026-12-26)

Classical toys only. Question: does every claim family have a break
test — seed sensitivity, shuffle/adversarial, budget clamp, hash
fail-loud — and what gaps could logic close?

| family | pinned | seed sensitivity | shuffle/adversarial | budget clamp | notes |
|---|---|---|---|---|---|
| a3 | 12 | two disjoint sets | timid-mirror danger arm | n/a (MSE ratios) | ceiling-free 12/12 |
| e3 | 11 | two disjoint sets | false-symmetry refusal 0/4096 | n/a | 11/11 |
| b3 | 12 | two disjoint sets | wrong-control arm | eta-matched arms | ceiling 7/12 kept |
| d3 | 12 | two disjoint sets | poison arms, invariance 0.0 | n/a | ceiling 11/12 kept |
| cascade-triad | 7 | two disjoint sets | eta-matched/heuristic/leak variants | eta arms | FAILs kept |
| equal-budget-holo | 4 | two disjoint sets | budget-swap (companion B1-B4) | exact scalar counts asserted | break-us-first |
| dna-locality | 5 | 192/arm paired, Bonferroni | shuffled-champion margin in source | n/a | 5/5 |
| companion-break | 8 (unpinned) | two disjoint sets | alignment/cross-run/label shuffle | exact counts | R3 FAIL kept |
| r3-seed-specific | 5 (unpinned) | two disjoint sets + common-truth control | alignment/cross-run/label shuffle | identical marginals | 5/5, new version |

Kit-level (all families): hash fail-loud before metrics
(`--expect-sha256`, flipped-bit fixture in `check.py`), seed-file
schema + set1/set2 disjointness enforced by runner before metrics
(added 2026-12-26), claims.json schema + MANIFEST.sha256 integrity +
deterministic-rerun identity in `check.py` (added 2026-12-26),
derangement of cross-run pairing asserted in code (latent fixed-point
repair added 2026-12-26; published companion numbers unchanged,
verified by rerun 7/8).

Remaining gaps logic cannot close here: external replication still
zero (needs a person, withheld seeds); companion-break and
r3-seed-specific pinned in claims.json kit v2 (76 pinned claims
unchanged — pinning them is a versioned kit decision for Jean);
CI workflow file cannot ride the GitHub App snapshot push (Jean adds
via web UI); no claim family has a compute/time budget clamp beyond
stored-scalar counts (runtimes reported per family instead).
