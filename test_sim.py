# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
from sim import auc, run_set

class TestToy(unittest.TestCase):
    def test_auc_chance_and_perfect(self):
        self.assertAlmostEqual(auc([1, 2], [1, 2]), 0.5)
        self.assertEqual(auc([3, 4], [1, 2]), 1.0)
    def test_score_replicates(self):
        self.assertEqual(run_set(26610000)["score"], 8)
        self.assertEqual(run_set(26610100)["score"], 8)
    def test_fails_kept(self):
        r = run_set(26610000)
        self.assertFalse(r["H3"]["pass"]); self.assertFalse(r["H5"]["pass"])

if __name__ == "__main__":
    unittest.main()
