# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Kit check: happy path AND fail-loud path of the hash verifier.

Reviewer-requested (2026-12-26): a future refactor must not be able to
turn hash verification back into a warning. This check FAILS if the
flipped-bit fixture exits 0, writes a report, or does not print
HASH MISMATCH. Dummy fixtures only; real sealed seeds are never read.

Run:  python3 check.py
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(KIT, "fixtures")


def run(args, cwd):
    return subprocess.run([sys.executable,
                           os.path.join(KIT, "run_replication.py")] + args,
                          cwd=cwd, capture_output=True, text=True)


def main():
    meta = json.load(open(os.path.join(FIX, "FIXTURE.json")))
    intact = os.path.join(FIX, meta["intact_file"])
    flipped = os.path.join(FIX, meta["flipped_file"])
    expect = meta["intact_sha256"]
    # Fixture integrity: committed files must match documented hashes.
    for path, key in ((intact, "intact_sha256"),
                      (flipped, "flipped_sha256")):
        actual = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert actual == meta[key], f"fixture drift: {path} {actual}"
    print("fixture integrity PASS (dummy only, hashes as documented)")
    with tempfile.TemporaryDirectory() as td:
        # Fail-loud path FIRST: flipped bit must be rejected before metrics.
        out = os.path.join(td, "must-not-exist.json")
        r = run(["--seeds", flipped, "--expect-sha256", expect,
                 "--families", "companion-break", "--out", out], td)
        assert r.returncode != 0, (
            "FAIL-LOUD BROKEN: flipped-bit fixture exited 0; verifier "
            "may have become a warning\n" + r.stdout + r.stderr)
        assert "HASH MISMATCH" in r.stderr, r.stderr
        assert not os.path.exists(out), (
            "FAIL-LOUD BROKEN: report written despite hash mismatch")
        print(f"fail-loud PASS: flipped-bit fixture rejected, "
              f"exit {r.returncode}, no report")
        # Happy path: intact dummy + its commitment proceeds.
        out2 = os.path.join(td, "ok.json")
        r = run(["--seeds", intact, "--expect-sha256", expect,
                 "--families", "companion-break", "--out", out2], td)
        assert r.returncode == 0, r.stdout + r.stderr
        assert os.path.exists(out2)
        print("happy path PASS: intact dummy verified and ran")
    # Claims schema: 76 pinned, unique ids, known families, frozen bars.
    doc = json.load(open(os.path.join(KIT, "claims.json")))
    claims = doc["claims"]
    assert doc["n_claims_per_set"] == len(claims) == 76, len(claims)
    ids = [c["id"] for c in claims]
    assert len(set(ids)) == 76, "duplicate claim ids"
    known = {"a3", "e3", "b3", "d3", "cascade-triad",
             "equal-budget-holo", "dna-locality",
             "companion-break", "r3-seed-specific"}
    for c in claims:
        assert c["family"] in known, c
        assert isinstance(c["expected_pass"], bool), c
        assert c["frozen_bar"] and c["source"] and c["observed_internal"], c
    print("claims schema PASS (76 pinned, unique, frozen bars present)")
    # Manifest integrity: every listed kit file matches its SHA-256.
    man = os.path.join(KIT, "MANIFEST.sha256")
    n = 0
    for line in open(man):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        actual = hashlib.sha256(
            open(os.path.join(KIT, rel.strip()), "rb").read()).hexdigest()
        assert actual == digest, f"manifest drift: {rel}"
        n += 1
    assert n >= 20, n
    print(f"manifest integrity PASS ({n} files)")
    # Deterministic rerun identity: same dummy seeds, same claim values.
    with tempfile.TemporaryDirectory() as td:
        outs = []
        for i in (1, 2):
            out = os.path.join(td, f"rerun{i}.json")
            r = run(["--seeds", intact, "--expect-sha256", expect,
                     "--families", "companion-break", "--out", out], td)
            assert r.returncode == 0, r.stdout + r.stderr
            rep = json.load(open(out))
            outs.append({sn: rep["sets"][sn]["companion-break"]["claims"]
                         for sn in rep["sets"]})
        assert outs[0] == outs[1], "deterministic rerun mismatch"
    print("deterministic rerun PASS (identical claim values, dummy seeds)")
    print("check.py: ALL PASS (fail-loud + happy + claims + manifest + rerun)")


if __name__ == "__main__":
    main()
