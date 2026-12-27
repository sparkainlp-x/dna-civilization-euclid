# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Hash-mismatch + companion smoke tests. Dummy manifest only; real sealed
seeds are never read or touched here."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))


def run(args, cwd):
    return subprocess.run([sys.executable,
                           os.path.join(KIT, "run_replication.py")] + args,
                          cwd=cwd, capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory() as td:
        dummy = os.path.join(td, "dummy.json")
        assert run(["--make-dummy-seeds", dummy], td).returncode == 0
        good_sha = hashlib.sha256(open(dummy, "rb").read()).hexdigest()
        # H1: flip one bit in a copy; runner must fail loudly, no report
        data = bytearray(open(dummy, "rb").read())
        data[len(data) // 2] ^= 0x01
        flipped = os.path.join(td, "flipped.json")
        open(flipped, "wb").write(bytes(data))
        out = os.path.join(td, "should-not-exist.json")
        r = run(["--seeds", flipped, "--expect-sha256", good_sha,
                 "--families", "companion-break", "--out", out], td)
        assert r.returncode != 0, r.stdout + r.stderr
        assert "HASH MISMATCH" in r.stderr, r.stderr
        assert not os.path.exists(out)
        print("H1 PASS: bit-flipped manifest rejected before metrics,",
              "exit", r.returncode)
        # H2: intact manifest + its hash proceeds
        out2 = os.path.join(td, "ok.json")
        r = run(["--seeds", dummy, "--expect-sha256", good_sha,
                 "--families", "companion-break", "--out", out2], td)
        assert r.returncode == 0, r.stdout + r.stderr
        rep = json.load(open(out2))
        for s in ("set1", "set2"):
            claims = rep["sets"][s]["companion-break"]["claims"]
            scored = {k: v["pass"] for k, v in claims.items()
                      if not k.startswith("_")}
            print(s, scored)
        print("H2 PASS: intact manifest verified and ran")
    print("all companion hash tests pass")


if __name__ == "__main__":
    main()
