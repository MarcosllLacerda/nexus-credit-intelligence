import os
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from nexus.data import (
    BILL,
    DEMO,
    FIN,
    MONTHS,
    PAY,
    STATUS,
    TARGET,
    features,
    fixture,
    monthly,
    read_zip,
    split,
    validate,
)
from nexus.model import column_sets


def test_schema_and_target_reject_duplicates_and_out_of_domain():
    data = fixture(240)
    with pytest.raises(ValueError, match="ID"):
        validate(pd.concat([data, data.iloc[[0]]]))
    data.loc[0, TARGET] = 2
    with pytest.raises(ValueError, match="evento-alvo"):
        validate(data)


def test_unsafe_archive_rejected(tmp_path):
    path = tmp_path / "broken.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("../customer.xls", "fake")
    with pytest.raises(ValueError, match="exclusivamente"):
        read_zip(path)
    assert list(tmp_path.iterdir()) == [path]


def test_monthly_preserves_order_values_and_key():
    frame = fixture(250)
    long = monthly(frame)
    assert len(long) == 1500
    assert not long.duplicated(["id", "month"]).any()
    assert list(long.month.unique()) == MONTHS
    for month, bill, payment, status in zip(MONTHS, BILL, PAY, STATUS, strict=True):
        actual = long.loc[long.month == month].reset_index(drop=True)
        np.testing.assert_array_equal(actual.bill, frame[bill])
        np.testing.assert_array_equal(actual.payment, frame[payment])
        np.testing.assert_array_equal(actual.status, frame[status])


def test_features_chronology_zero_division_and_special_codes():
    data = fixture().iloc[:2].copy()
    data.loc[0, BILL] = [-20, -10, 0, 10, 20, 30]
    data.loc[0, STATUS] = [2, 1, -2, 0, 1, 3]
    data.loc[1, "limit_bal"] = 0
    data.loc[1, PAY] = 0
    result = features(data)
    assert result.loc[0, "bill_trend"] == pytest.approx(10)
    assert result.loc[0, "bill_min"] == -20
    assert result.loc[0, "late_months"] == 4
    assert result.loc[0, "late_run_max"] == 2
    assert result.loc[0, "late_run_latest"] == 2
    assert result.loc[0, "late_recoveries"] == 1
    assert np.isnan(result.loc[1, "util_latest"])
    assert result.loc[1, "zero_pay_months"] == 6
    np.testing.assert_allclose(result.loc[0, FIN], features(data.loc[[0], FIN]).loc[0, FIN])


def test_splits_reproducible_aligned_and_features_exclude_leakage():
    data = fixture(500)
    manifest = split(data)
    pd.testing.assert_frame_equal(manifest, split(data))
    assert manifest.groupby("split").size().to_dict() == {
        "train": 300,
        "validation": 50,
        "calibration": 50,
        "test": 100,
    }
    assert manifest.id.is_unique and set(manifest.id) == set(data.id)
    split_monthly = monthly(data).merge(manifest, on="id", validate="many_to_one")
    assert (split_monthly.groupby("id").split.nunique() == 1).all()
    sets = column_sets(features(data))
    assert set(DEMO).issubset(sets["A"])
    for label, cols in sets.items():
        assert {"id", TARGET}.isdisjoint(cols)
        if label != "A":
            assert set(DEMO).isdisjoint(cols)


@pytest.mark.skipif(not os.getenv("NEXUS_TEST_ZIP"), reason="requer arquivo UCI")
def test_real_attached_xls():
    _, frame, header, sha = read_zip(Path(os.environ["NEXUS_TEST_ZIP"]))
    assert header == 2 and len(sha) == 64
    assert len(frame) == 30_000 and len(monthly(frame)) == 180_000
    assert int(frame[TARGET].sum()) == 6636
    assert int(frame.limit_bal.sum()) == 5_024_529_680


def test_ingestion_repeatable_for_same_profile(tmp_path, monkeypatch):
    from nexus import data

    monkeypatch.setattr(data, "ROOT", tmp_path)
    first = data.ingest("demo")
    expected = pd.read_parquet(tmp_path / "silver/monthly.parquet")
    second = data.ingest("demo")
    pd.testing.assert_frame_equal(pd.read_parquet(tmp_path / "silver/monthly.parquet"), expected)
    assert first["split_sha256"] == second["split_sha256"]
    assert first["rows"] == second["rows"] == len(expected) // 6


def test_split_manifest_rejects_reassigned_clients(tmp_path):
    from nexus.data import read_membership, split_digest

    source = fixture()
    membership = split(source).reset_index(drop=True)
    manifest = {"split_sha256": split_digest(membership)}
    (tmp_path / "silver").mkdir()
    path = tmp_path / "silver/splits.parquet"
    membership.to_parquet(path)
    assert len(read_membership(tmp_path, source.set_index("id"), manifest)) == len(source)
    legacy = {"split_sha256": split_digest(membership, lineterminator="\r\n")}
    assert read_membership(tmp_path, source.set_index("id"), legacy).index.is_unique
    indices = [membership.index[membership["split"].eq(scope)][0] for scope in ("train", "test")]
    membership.loc[indices, "split"] = membership.loc[indices, "split"].to_list()[::-1]
    membership.to_parquet(path)
    with pytest.raises(ValueError, match="partição em disco"):
        read_membership(tmp_path, source.set_index("id"), manifest)
