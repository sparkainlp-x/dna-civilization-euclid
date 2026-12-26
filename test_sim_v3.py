# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import unittest
from sim import run_set
from sim_v2 import run_set_v2
from sim_v3 import run_set_v3


class TestV3(unittest.TestCase):
    def test_v3_full_score_both_sets(self):
        self.assertEqual(run_set_v3(26630000)["score"], 10)
        self.assertEqual(run_set_v3(26630100)["score"], 10)

    def test_equal_budget_and_plural_anchors(self):
        r = run_set_v3(26630000)
        self.assertEqual(r["H3"]["stored_scalars_each_arm"], 512)
        self.assertGreater(r["H3"]["corr_holographic_equal_budget"], 0.90)
        self.assertGreater(r["H5"]["ratio_plural"], 0.80)
        self.assertLess(r["H5"]["ratio_single"], 0.10)

    def test_history_kept(self):
        self.assertEqual(run_set(26610000)["score"], 8)       # V1 FAILs kept
        self.assertEqual(run_set_v2(26620000)["score"], 10)   # V2 A
        v2b = run_set_v2(26620100)
        self.assertEqual(v2b["score"], 9)                      # V2 B H8 FAIL kept
        self.assertFalse(v2b["H8"]["pass"])


if __name__ == "__main__":
    unittest.main()
