<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Withheld-seed commitment — anti-cherry-pick protocol

Classical toys only; honest limits; FAILs kept. Two paths, either counts.
Both exist so nobody — author or replicator — can pick seeds after seeing
results.

## Path A — sealed seeds held by Jean (preferred)

A seed file was generated 2026-12-26 (128 seeds × 2 sets; 192 × 2 for DNA
locality), stored sealed locally by Jean, **not published anywhere**. Its
commitment:

- SHA-256 of `SEALED-seeds.json`: `9b9cee34ca1ff91883ea456f634901f53c0a31d4f562b7029cbc3ba779ab0c88`
- Claim thresholds: `claims.json` (76 claims/set, kit v2; sealed seeds/hash unchanged from v1, frozen bars, expected
  verdict pattern including ceiling FAILs).

Protocol:
1. Replicator publicly commits to run the kit as-is (e.g. issue/comment on
   the repo, or email Jean) naming the families and this seed hash, **before**
   receiving seeds.
2. Jean releases `SEALED-seeds.json` to the replicator. Replicator verifies
   its SHA-256 equals the hash above before running.
3. Replicator runs `python3 run_replication.py --seeds SEALED-seeds.json
   --expect-sha256 9b9cee34ca1ff91883ea456f634901f53c0a31d4f562b7029cbc3ba779ab0c88`
   (runner verifies the hash before any metric and refuses on mismatch),
   reports **all** results via REPORT-TEMPLATE.md, pass or fail.
4. After the report, the seed file may be published so anyone can re-run;
   a fresh sealed file is generated for any next replicator (seeds are
   single-use as "withheld").

## Path B — replicator-generated seeds, hash-chained

No need to wait for Jean:
1. Pick a secret phrase. Generate seeds deterministically:
   `python3 run_replication.py --derive-seeds "your secret phrase" --out-seeds seeds.json`
   (derivation: seed = first 8 hex of sha256(phrase|tag|i) mod (2^31−1000000),
   tags main1/main2/dna1/dna2 — see runner source).
2. **Before running anything**, publish SHA-256 of `seeds.json` (the command
   prints it) somewhere timestamped you cannot quietly edit (repo issue,
   public post, email to Jean).
3. Run both sets, all claimed families. Report every run — including a
   crashed or aborted first attempt — in REPORT-TEMPLATE.md.
4. In the report, reveal the phrase so anyone can regenerate the exact
   seeds and verify the pre-run hash. One phrase = one replication attempt;
   generating a second phrase after seeing results and reporting only that
   is cherry-picking and voids the claim.

## Either path

- Dummy seeds (`--make-dummy-seeds`) are for checking your environment only
  and never count.
- Internal runs by Jean/his agents never count as external replication,
  however labelled.
- Report the seeds-file SHA-256 from the runner output; it must match the
  commitment.
