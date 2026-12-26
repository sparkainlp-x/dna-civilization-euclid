# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Tests for Experiment N1 audit.py. Classical toy only.
Smoke seed 990011 is not an experiment seed."""
import numpy as np

import audit


def test_quantize_deadband():
    # sub-half-step signal changes produce no report change
    assert audit.quantize(np.array([0.0, 0.05, -0.05])) .tolist() == [0.0, 0.0, 0.0]
    assert audit.quantize(np.array([0.07]))[0] == audit.DELTA


def test_subtractive_dither_error_uniform_independent_of_signal():
    rng = np.random.default_rng(3)
    for x in (0.0, 0.03, 0.11, -0.27):
        u = rng.uniform(-1, 1, size=200000)
        err = audit.deliver_report(np.full_like(u, x), u, audit.DELTA,
                                   0.50, "subtract") - x
        assert abs(err.mean()) < 0.002
        assert abs(err.var() - audit.DELTA ** 2 / 12) < 0.00005
        assert err.min() >= -audit.DELTA / 2 - 1e-9
        assert err.max() <= audit.DELTA / 2 + 1e-9


def test_overdose_plateau_error_same_distribution():
    rng = np.random.default_rng(4)
    u = rng.uniform(-1, 1, size=200000)
    err = audit.deliver_report(np.full_like(u, 0.03), u, audit.DELTA,
                               1.00, "subtract") - 0.03
    assert abs(err.mean()) < 0.002
    assert abs(err.var() - audit.DELTA ** 2 / 12) < 0.00005


def test_sham_breaks_alignment_adds_variance():
    rng = np.random.default_rng(5)
    u = rng.uniform(-1, 1, size=(6, 8))
    r = np.zeros((6, 8))
    sham = audit.deliver_report(r, u, audit.DELTA, 0.50, "sham")
    sub = audit.deliver_report(r, u, audit.DELTA, 0.50, "subtract")
    assert not np.allclose(sham, sub)


def test_r_hat_variance_calibrated():
    assert abs(audit.r_hat(audit.DELTA)
               - (0.0004 + 0.12 ** 2 / 12)) < 1e-12
    assert audit.ARMS["clean"]["r_hat"] == audit.R_REPORT
    assert audit.ARMS["quant"]["r_hat"] == audit.ARMS["dither05"]["r_hat"]


def test_kalman_gains_bounded():
    g = audit.kalman_gains(audit.r_hat(audit.DELTA))
    assert g.shape == (audit.T + 1, 2)
    assert np.all(g >= 0) and np.all(g <= 1)


def test_seed_sets_fresh_disjoint():
    a, b = audit.PRIMARY_SEEDS, audit.ROBUST_SEEDS
    assert len(a) == len(b) == 128 and not set(a) & set(b)
    assert a[0] == 81001 and b[0] == 82001
    for lo in (41001, 47001, 51001, 61001, 67001, 77001, 83001, 85001):
        assert not set(a + b) & set(range(lo, lo + 128))


def test_smoke_seed_runs_all_arms():
    out = audit.simulate_seed(990011)
    assert set(out) == set(audit.DRIFT_ARMS + audit.NODRIFT_ARMS)
    for rec in out.values():
        assert np.isfinite(rec["mse"]) and rec["mse"] > 0
