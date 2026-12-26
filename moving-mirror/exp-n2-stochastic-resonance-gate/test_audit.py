# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment N2 audit.py. Classical toy only.
Smoke seed 990012 is not an experiment seed."""
import numpy as np

import audit


def test_gate_disp_msq_and_eta_mean_shift():
    H0 = np.zeros((audit.K, audit.D))
    h = np.zeros((audit.K, audit.D))
    h[0, :] = 0.1
    disp = audit.gate_disp_msq(h, H0)
    assert abs(disp[0] - audit.GATE_MSQ) < 1e-12
    # E[disp_sr] = disp + eta_var (matched-threshold identity)
    rng = np.random.default_rng(7)
    eta = np.sqrt(0.005) * rng.normal(size=(20000, audit.K, audit.D))
    vals = np.mean(eta ** 2, axis=2)
    assert abs(vals.mean() - 0.005) < 0.0002


def test_matched_threshold_is_mean_shift():
    assert audit.MATCHED_GATE_MSQ == audit.GATE_MSQ - 0.005
    assert audit.ARMS["sr05"]["gate_noise_var"] == 0.005
    assert audit.ARMS["matched_s"]["gate_noise_var"] == 0.0
    assert audit.ARMS["sham_s"]["gate_noise_var"] == 0.0
    assert audit.ARMS["sham_s"]["sham_target_var"] == 0.005


def test_kalman_gains_bounded():
    g = audit.kalman_gains(audit.R_REPORT)
    assert np.all(g >= 0) and np.all(g <= 1)


def test_seed_sets_fresh_disjoint():
    a, b = audit.PRIMARY_SEEDS, audit.ROBUST_SEEDS
    assert len(a) == len(b) == 128 and not set(a) & set(b)
    assert a[0] == 83001 and b[0] == 84001
    for lo in (41001, 47001, 51001, 61001, 67001, 77001, 81001, 85001):
        assert not set(a + b) & set(range(lo, lo + 128))


def test_smoke_seed_runs_all_arms():
    out = audit.simulate_seed(990012)
    assert set(out) == set(audit.DRIFT_ARMS + audit.NODRIFT_ARMS)
    for rec in out.values():
        assert np.isfinite(rec["avg_mse"]) and rec["avg_mse"] > 0
    assert out["ungated_s"]["gate_open_frac"] == 1.0
