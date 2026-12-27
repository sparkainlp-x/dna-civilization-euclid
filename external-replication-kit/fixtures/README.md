<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->
# Hash-verifier fixtures — DUMMY ONLY

These are dry-run dummy seeds (`--make-dummy-seeds`), **never** real
sealed seeds. They exist so the fail-loud path of the hash verifier is
tested on every check run, not just the happy path (reviewer suggestion,
2026-12-26).

- `dummy-seeds.json` — intact dummy manifest.
  SHA-256: `4b2b6e4c0ab950aa5240634c2dca5af7bbacc2e115fe387b958928e057973492`
- `dummy-seeds-flipped-bit.json` — same file with one bit flipped
  (XOR 0x01 at byte offset 4734).
  SHA-256: `de7bd85ded6156002b0c750a3ad29679641c61a63fc28439a818e50caa071fdd`
- `FIXTURE.json` — machine-readable copy of the above; `check.py`
  asserts the committed files still match these hashes.

Expected behaviour with `--expect-sha256 <intact hash>`: intact file
passes and runs; flipped file exits nonzero, prints `HASH MISMATCH`,
and writes no report. If a refactor ever turns verification into a
warning, `python3 check.py` fails.
