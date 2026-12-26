# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment A audit.py. Classical toy only."""
import unittest

import numpy as np

import audit


class TestMirrorMath(unittest.TestCase):
    def test_calibration_identity_recovers_home(self):
        # At centroid equilibrium c = a + [beta/(alpha+beta)](h-a),
        # the calibrated inversion with G=(alpha+beta)/beta returns h.
        rng = np.random.default_rng(7)
        a = rng.normal(size=(audit.K, audit.D))
        h = rng.normal(size=(audit.K, audit.D))
        c = a + (audit.BETA / (audit.ALPHA + audit.BETA)) * (h - a)
        self.assertAlmostEqual(audit.G_CAL, 5.0)
        np.testing.assert_allclose(audit.infer_home(a, c, audit.G_CAL), h,
                                   atol=1e-12)

    def test_wrong_gain_overshoots(self):
        a = np.zeros((audit.K, audit.D))
        h = np.ones((audit.K, audit.D))
        c = a + (audit.BETA / (audit.ALPHA + audit.BETA)) * (h - a)
        inferred = audit.infer_home(a, c, audit.G_WRONG)
        np.testing.assert_allclose(inferred, 2.0 * h, atol=1e-12)

    def test_clip_bounds_step(self):
        step = np.array([-10.0, -0.1, 0.1, 10.0])
        np.testing.assert_allclose(audit.clipped_step(step),
                                   [-audit.CLIP, -0.1, 0.1, audit.CLIP])


class TestMetrics(unittest.TestCase):
    def test_assignment_perfect_at_homes(self):
        rng = np.random.default_rng(11)
        H = rng.normal(size=(audit.K, audit.D)) * 3
        X = np.repeat(H[None], audit.N, axis=0)
        self.assertEqual(audit.assignment_accuracy(X, H), 1.0)

    def test_diversity_ratio_one_at_homes_and_scales(self):
        rng = np.random.default_rng(13)
        H = rng.normal(size=(audit.K, audit.D))
        X = np.repeat(H[None], audit.N, axis=0)
        self.assertAlmostEqual(audit.arm_metrics(X, H)["diversity_ratio"],
                               1.0, places=12)
        centre = H.mean(axis=0, keepdims=True)
        X_scaled = np.repeat((centre + 0.2 * (H - centre))[None],
                             audit.N, axis=0)
        self.assertAlmostEqual(
            audit.arm_metrics(X_scaled, H)["diversity_ratio"], 0.2,
            places=10)

    def test_mse_zero_at_homes(self):
        rng = np.random.default_rng(17)
        H = rng.normal(size=(audit.K, audit.D))
        X = np.repeat(H[None], audit.N, axis=0)
        self.assertEqual(audit.arm_metrics(X, H)["mse"], 0.0)


class TestProtocol(unittest.TestCase):
    def test_seed_sets_fresh_disjoint_sized(self):
        self.assertEqual(len(audit.PRIMARY_SEEDS), 128)
        self.assertEqual(len(audit.ROBUST_SEEDS), 128)
        self.assertEqual(audit.PRIMARY_SEEDS[0], 41001)
        self.assertEqual(audit.PRIMARY_SEEDS[-1], 41128)
        self.assertEqual(audit.ROBUST_SEEDS[0], 42001)
        self.assertEqual(audit.ROBUST_SEEDS[-1], 42128)
        self.assertTrue(set(audit.PRIMARY_SEEDS).isdisjoint(
            audit.ROBUST_SEEDS))
        old = set(range(26610000, 26640000))
        self.assertTrue(set(audit.PRIMARY_SEEDS).isdisjoint(old))
        self.assertTrue(set(audit.ROBUST_SEEDS).isdisjoint(old))

    def test_frozen_parameters(self):
        self.assertEqual((audit.K, audit.D, audit.N, audit.T), (6, 8, 64, 200))
        self.assertEqual((audit.ALPHA, audit.BETA), (0.20, 0.05))
        self.assertEqual((audit.DRIFT_SD, audit.REPORT_SD, audit.LAG,
                          audit.GAMMA, audit.G_WRONG, audit.CLIP),
                         (0.02, 0.02, 3, 0.20, 10.0, 0.25))

    def test_simulate_seed_deterministic_finite_all_arms(self):
        r1 = audit.simulate_seed(41001)
        r2 = audit.simulate_seed(41001)
        self.assertEqual(set(r1), set(audit.DRIFT_ARMS + audit.NODRIFT_ARMS))
        for arm in r1:
            for metric in ("mse", "diversity_ratio", "assignment"):
                self.assertTrue(np.isfinite(r1[arm][metric]))
                self.assertEqual(r1[arm][metric], r2[arm][metric])
            self.assertGreaterEqual(r1[arm]["assignment"], 0.0)
            self.assertLessEqual(r1[arm]["assignment"], 1.0)

    def test_claim_bars_match_prereg(self):
        # Synthetic aggregate where every claim sits exactly on its bar
        # boundary side; checks evaluate_claims uses prereg bars.
        agg = {arm: {"mse": 1.0, "diversity_ratio": 1.0, "assignment": 1.0}
               for arm in audit.DRIFT_ARMS + audit.NODRIFT_ARMS}
        agg["tracked"]["mse"] = 0.35
        agg["oracle"]["mse"] = 0.175          # tracked = 2.00 * oracle
        agg["static"]["mse"] = 1.0            # tracked = 0.35 * static
        agg["tracked0"]["mse"] = 1.35
        agg["static0"]["mse"] = 1.0
        agg["tracked"]["diversity_ratio"] = 0.70
        agg["single"]["diversity_ratio"] = 0.40
        agg["tracked"]["assignment"] = 0.90
        agg["single"]["assignment"] = 0.75
        agg["danger"]["mse"] = 1.20 * 0.35
        claims = audit.evaluate_claims(agg)
        self.assertEqual(len(claims), 9)
        # C3 needs static >= 3*oracle: 1.0 >= 0.525 true; all pass here.
        self.assertTrue(all(c["pass"] for c in claims.values()),
                        claims)


if __name__ == "__main__":
    unittest.main()
