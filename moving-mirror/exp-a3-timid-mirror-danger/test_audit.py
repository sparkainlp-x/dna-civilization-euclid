# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment A3 audit.py. Classical toy only.
Uses seed 990001 (not an experiment seed) for the smoke test."""
import unittest

import numpy as np

import audit


class TestFilterMath(unittest.TestCase):
    def test_filter_matrices_calibrated(self):
        F, Q = audit.filter_matrices(audit.BETA)
        np.testing.assert_allclose(F, [[1.0, 0.0], [0.05, 0.75]])
        self.assertAlmostEqual(Q[0, 0], 0.0004)
        self.assertAlmostEqual(Q[0, 1], 0.05 * 0.0004)
        self.assertAlmostEqual(Q[1, 1],
                               0.05 ** 2 * 0.0004 + 0.05 ** 2 / 64)

    def test_covariance_stays_symmetric_psd_gain_bounded(self):
        for beta_hat in (audit.BETA_HAT, audit.BETA_HAT_BETADANGER):
            P = np.diag([0.0, audit.P0_CENT])
            gain, P = audit.kalman_cov_step(P, beta_hat, do_predict=False)
            for _ in range(300):
                gain, P = audit.kalman_cov_step(P, beta_hat,
                                                do_predict=True)
                np.testing.assert_allclose(P, P.T, atol=1e-15)
                self.assertTrue(np.all(np.linalg.eigvalsh(P) >= -1e-15))
                self.assertTrue(np.all(gain >= 0.0))
                self.assertTrue(np.all(gain <= 1.0))
            if beta_hat == audit.BETA_HAT:
                # Calibrated steady-state home-estimate error var
                # (exact covariance iteration: ~0.0036) is below the
                # gate threshold; danger model var is larger.
                self.assertLess(P[0, 0], audit.GATE_MSQ)
                self.assertGreater(P[0, 0], 0.0)

    def test_gate_disp_msq(self):
        H0 = np.zeros((audit.K, audit.D))
        h = np.zeros((audit.K, audit.D))
        h[0, :] = 0.1                      # msq exactly at threshold
        disp = audit.gate_disp_msq(h, H0)
        self.assertAlmostEqual(disp[0], audit.GATE_MSQ)
        self.assertTrue(np.all(disp[1:] == 0.0))

    def test_velocity_target_damped_and_ablatable(self):
        h = np.ones((audit.K, audit.D))
        v = np.full((audit.K, audit.D), 0.02)
        np.testing.assert_allclose(
            audit.target_anchor(h, v, audit.LAMBDA_V),
            1.0 + 0.50 * audit.LAG * 0.02)
        np.testing.assert_allclose(audit.target_anchor(h, v, 0.0), h)

    def test_clip_bounds_step(self):
        step = np.array([-10.0, -0.1, 0.1, 10.0])
        np.testing.assert_allclose(audit.clipped_step(step),
                                   [-audit.CLIP, -0.1, 0.1, audit.CLIP])


class TestMetrics(unittest.TestCase):
    def test_assignment_and_diversity_at_homes(self):
        rng = np.random.default_rng(11)
        H = rng.normal(size=(audit.K, audit.D)) * 3
        X = np.repeat(H[None], audit.N, axis=0)
        m = audit.arm_metrics(X, H)
        self.assertEqual(m["mse"], 0.0)
        self.assertEqual(m["assignment"], 1.0)
        self.assertAlmostEqual(m["diversity_ratio"], 1.0, places=12)


class TestProtocol(unittest.TestCase):
    def test_seed_sets_fresh_disjoint_sized(self):
        self.assertEqual(len(audit.PRIMARY_SEEDS), 128)
        self.assertEqual(len(audit.ROBUST_SEEDS), 128)
        self.assertEqual((audit.PRIMARY_SEEDS[0], audit.PRIMARY_SEEDS[-1]),
                         (61001, 61128))
        self.assertEqual((audit.ROBUST_SEEDS[0], audit.ROBUST_SEEDS[-1]),
                         (62001, 62128))
        used = set()
        for lo, hi in ((41001, 42128), (43001, 44128), (45001, 46128),
                       (47001, 48128), (51001, 52128)):
            used |= set(range(lo, hi + 1))
        self.assertTrue(set(audit.PRIMARY_SEEDS).isdisjoint(used))
        self.assertTrue(set(audit.ROBUST_SEEDS).isdisjoint(used))
        self.assertTrue(set(audit.PRIMARY_SEEDS).isdisjoint(
            audit.ROBUST_SEEDS))

    def test_frozen_parameters(self):
        self.assertEqual((audit.K, audit.D, audit.N, audit.T),
                         (6, 8, 64, 200))
        self.assertEqual((audit.ALPHA, audit.BETA), (0.20, 0.05))
        self.assertEqual((audit.DRIFT_SD, audit.REPORT_SD, audit.LAG,
                          audit.CLIP), (0.02, 0.02, 3, 0.25))
        self.assertEqual(audit.BETA_HAT_BETADANGER, audit.BETA / 4.0)
        self.assertEqual(audit.Q_HAT_DANGER, audit.Q_HOME / 16.0)
        self.assertEqual((audit.RHO_V, audit.LAMBDA_V, audit.GATE_MSQ),
                         (0.90, 0.50, 0.010))

    def test_simulate_seed_deterministic_finite_all_arms(self):
        r1 = audit.simulate_seed(990001)
        r2 = audit.simulate_seed(990001)
        self.assertEqual(set(r1),
                         set(audit.DRIFT_ARMS + audit.NODRIFT_ARMS))
        for arm in r1:
            for metric in ("mse", "diversity_ratio", "assignment"):
                self.assertTrue(np.isfinite(r1[arm][metric]))
                self.assertEqual(r1[arm][metric], r2[arm][metric])
        # Regression: the new mirror must actually move its anchor
        # under drift (tracked/ungated differ from static).
        self.assertNotEqual(r1["tracked"]["mse"], r1["static"]["mse"])
        self.assertNotEqual(r1["ungated"]["mse"], r1["static"]["mse"])
        for arm in ("tracked", "danger", "tracked0"):
            self.assertGreaterEqual(r1[arm]["gate_open_frac"], 0.0)
            self.assertLessEqual(r1[arm]["gate_open_frac"], 1.0)
            self.assertGreaterEqual(r1[arm]["clip_frac"], 0.0)
            self.assertLessEqual(r1[arm]["clip_frac"], 1.0)

    def test_claim_bars_match_prereg(self):
        # Synthetic aggregate sitting on every bar boundary.
        agg = {arm: {"mse": 1.0, "diversity_ratio": 1.0,
                     "assignment": 1.0, "clip_frac": 0.0,
                     "gate_open_frac": 1.0}
               for arm in audit.DRIFT_ARMS + audit.NODRIFT_ARMS}
        agg["tracked"]["mse"] = 0.30        # C1 boundary (static = 1)
        agg["oracle"]["mse"] = 0.15         # C2: tracked = 2.00x oracle
        agg["tracked0"]["mse"] = 1.35       # C4 boundary (static0 = 1)
        agg["tracked"]["diversity_ratio"] = 0.90
        agg["single"]["diversity_ratio"] = 0.40
        agg["tracked"]["assignment"] = 0.9500001
        agg["single"]["assignment"] = 0.80  # damage ~0.15 (float-safe)
        agg["danger"]["mse"] = 1.20 * 0.30  # C9 boundary
        agg["tracked"]["clip_frac"] = 0.01  # C10 boundary
        agg["tracked"]["gate_open_frac"] = 0.90
        agg["tracked0"]["gate_open_frac"] = 0.05
        claims = audit.evaluate_claims(agg)
        self.assertEqual(len(claims), 12)
        self.assertTrue(all(c["pass"] for c in claims.values()), claims)


if __name__ == "__main__":
    unittest.main()
