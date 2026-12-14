import numpy as np
import pandas as pd
import pytest
from sklearn.model_selection import StratifiedKFold

from nexus.analytics import bh, drift_metric, policy
from nexus.model import calibrate, calibrated, curves, evaluations, risk_band, score


def test_score_monotone_finite_and_bands_ordered():
    points = np.linspace(0, 1, 1001)
    scores = score(points)
    assert scores.min() == 300 and scores.max() == 850
    assert np.all(np.diff(scores) <= 0)
    assert risk_band([0.01, 0.12, 0.25, 0.45]).tolist() == ["Baixo", "Moderado", "Alto", "Muito alto"]


def test_metrics_and_calibration_predictions():
    y = np.tile([0, 0, 0, 1, 1, 0, 1, 1], 15)
    p = np.tile([0.1, 0.2, 0.4, 0.3, 0.6, 0.7, 0.8, 0.9], 15)
    result = evaluations(y, p, 0.5)
    assert result["confusion"] == {"tn": 45, "fp": 15, "fn": 15, "tp": 45}
    assert result["gini"] == pytest.approx(2 * result["roc_auc"] - 1)
    method, fit, results = calibrate(p, y, StratifiedKFold(3, shuffle=True, random_state=42))
    assert len(results) == 3
    assert np.all((calibrated(method, fit, p) >= 0) & (calibrated(method, fit, p) <= 1))
    assert curves(y, p)["lift"][-1]["gains"] == pytest.approx(1)


def test_hypothetical_ead_lgd_caps_cost_and_empty_selection():
    frame = pd.DataFrame(
        {"limit_bal": [1000, 2000, 3000], "bill_amt1": [-5, 100, 250], "default_next_month": [0, 1, 0]}
    )
    p = np.array([0.1, 0.2, 0.7])
    outcome = policy(frame, p, 0.5, 0.5, "limit", 0.5, 100, 600, 50, 200)
    assert outcome["accepted"] == 2
    assert outcome["el"] == pytest.approx(0.1 * 0.5 * 500 + 0.2 * 0.5 * 600)
    assert outcome["cost"] == 250
    empty = policy(frame, p, 0, 0.4, "bill", 0.5, 100, 1000, 0, 0)
    assert empty["observed"] is None and empty["el"] == 0


def test_drift_missing_bin_and_bh_order():
    a = np.arange(100, dtype=float)
    assert drift_metric("x", a, a)["psi"] == pytest.approx(0)
    b = a.copy()
    b[:30] = np.nan
    drift = drift_metric("x", a, b)
    assert drift["psi"] > 0 and drift["missing_candidate"] == pytest.approx(0.3)
    np.testing.assert_allclose(bh([0.04, 0.001, 0.03]), [0.04, 0.003, 0.04])


def test_resampling_stays_in_training_rows_and_retains_minority_observations():
    from nexus.research import balance_indices

    target = np.array([0, 0, 1, 0, 1, 0, 0, 0])
    down = balance_indices(target, "undersample", np.random.default_rng(42))
    up = balance_indices(target, "oversample", np.random.default_rng(42))
    assert len(set(down)) == len(down) and np.bincount(target[down]).tolist() == [2, 2]
    assert set(up) == set(range(len(target))) and np.bincount(target[up]).tolist() == [6, 6]
