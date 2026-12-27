<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# INTERNAL DRY-RUN — NOT external replication

Run 2026-12-26 by Jean's own agent on dummy seeds
(`--make-dummy-seeds`, phrase `DUMMY-DRY-RUN-NOT-EXTERNAL`) to test the kit
end-to-end. This does **not** count as external replication; external
replication remains **zero** until someone else runs it under
SEED-COMMITMENT.md Path A or B.

Environment: Python 3.12.3, numpy 1.26.4. Total runtime 207.7 s (~3.5 min)
for both seed sets, all 7 families — expected runtime for a replicator:
order of minutes on a laptop CPU.

| set | family | PASS vs frozen bars | matches expected pattern | seconds |
|---|---|---|---|---|
| set1 | a3 | 12/12 | 12/12 | 29.4 |
| set1 | e3 | 11/11 | 11/11 | 2.2 |
| set1 | b3 | 7/12 | 12/12 | 18.8 |
| set1 | d3 | 11/12 | 12/12 | 21.3 |
| set1 | cascade-triad | 4/7 | 7/7 | 9.7 |
| set1 | equal-budget-holo | 1/4 | 4/4 | 0.7 |
| set1 | dna-locality | 5/5 | 5/5 | 11.7 |
| set2 | a3 | 12/12 | 12/12 | 29.0 |
| set2 | e3 | 11/11 | 11/11 | 2.1 |
| set2 | b3 | 7/12 | 12/12 | 21.6 |
| set2 | d3 | 11/12 | 12/12 | 29.4 |
| set2 | cascade-triad | 4/7 | 7/7 | 13.3 |
| set2 | equal-budget-holo | 1/4 | 4/4 | 1.1 |
| set2 | dna-locality | 5/5 | 5/5 | 17.2 |

Per set: 51/63 PASS vs frozen bars, 12/63 FAIL — all 12 FAILs are the
pinned ceiling/kept FAILs, so 63/63 verdicts match the expected pattern on
both dummy sets. FAILs kept, bars unmoved.

## Kit v2 dry-run (76 claims, 2026-12-26 evening)

Companion-break (8, CB-R3 expected FAIL) + r3-seed-specific (5) pinned:
63 -> **76 claims/set** (63 expected PASS, 13 expected FAIL). Sealed seeds
and commitment hash unchanged. Full dummy-seed run, all 9 families,
both sets: **194.4 s** total.

Per set: **63/76 PASS** vs frozen bars, 13/76 FAIL — every FAIL is a
pinned ceiling/kept FAIL (P1-P5, K3 inversion depth, CT-A1/B3/B4,
EB-C1/C2/C4, CB-R3), so **76/76 verdicts match the expected pattern**
on both dummy sets. Companion-break 7/8, r3-seed-specific 5/5 per set.
Internal only; external replication remains **zero**.
