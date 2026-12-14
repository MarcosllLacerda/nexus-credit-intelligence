"""Reproducible acquisition, validation, feature generation and customer splits."""

from __future__ import annotations

import hashlib
import io
import json
import os
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

SEED = 42
ROOT = Path(os.environ.get("NEXUS_RUNTIME", "runtime")).resolve()
URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
MEMBER = "default of credit card clients.xls"
TARGET = "default_next_month"
SOURCE_TARGET = "default payment next month"
STATUS = ["pay_6", "pay_5", "pay_4", "pay_3", "pay_2", "pay_0"]
BILL = [f"bill_amt{i}" for i in range(6, 0, -1)]
PAY = [f"pay_amt{i}" for i in range(6, 0, -1)]
DEMO = ["sex", "education", "marriage", "age"]
FIN = ["limit_bal", *STATUS, *BILL, *PAY]
MONTHS = pd.period_range("2005-04", "2005-09", freq="M").astype(str).tolist()
SCHEMA = {"id", TARGET, *DEMO, *FIN}
PARTITIONS = {"train", "validation", "calibration", "test"}


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    staging = path.with_suffix(".tmp")
    staging.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2))
    staging.replace(path)


def hash_file(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def split_digest(membership, lineterminator="\n"):
    payload = membership[["id", "split"]].sort_values("id").to_csv(index=False, lineterminator=lineterminator)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def read_membership(root, frame, manifest):
    membership = pd.read_parquet(root / "silver/splits.parquet")
    if (
        set(membership) != {"id", "split"}
        or not membership.id.is_unique
        or not pd.api.types.is_integer_dtype(membership.id)
        or set(membership.id) != set(frame.index)
        or set(membership["split"]) != PARTITIONS
    ):
        raise ValueError("A partição em disco diverge dos clientes ingeridos ou tem um esquema inválido.")
    digests = {split_digest(membership)}
    if not manifest.get("clients_sha256"):
        # Earlier manifests used the operating system's CSV line endings.
        digests.add(split_digest(membership, lineterminator="\r\n"))
    if manifest["split_sha256"] not in digests:
        raise ValueError("A partição em disco diverge do manifesto de ingestão.")
    return membership.set_index("id")


def acquire(path):
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    request = urllib.request.Request(URL, headers={"User-Agent": "Nexus-Credit-Intelligence"})
    with urllib.request.urlopen(request, timeout=40) as response:
        data = response.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("Arquivo de origem acima do tamanho suportado.")
    read_zip(io.BytesIO(data))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def read_zip(path):
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) != 1 or entries[0].filename != MEMBER:
            raise ValueError("O ZIP deve conter exclusivamente a planilha UCI esperada.")
        if entries[0].file_size > 12_000_000 or archive.testzip() is not None:
            raise ValueError("ZIP inválido ou acima do tamanho suportado.")
        xls = archive.read(entries[0])
    raw = pd.read_excel(io.BytesIO(xls), header=None, engine="xlrd")
    for row in range(min(5, len(raw))):
        headers = [str(value).strip().lower().replace(SOURCE_TARGET, TARGET) for value in raw.iloc[row]]
        if len(headers) == len(SCHEMA) and set(headers) == SCHEMA:
            records = raw.iloc[row + 1 :].reset_index(drop=True)
            records.columns = [str(value).strip() for value in raw.iloc[row]]
            frame = records.copy()
            frame.columns = headers
            return records, validate(frame), row + 1, hashlib.sha256(xls).hexdigest()
    raise ValueError("Cabeçalho UCI não identificado.")


def validate(frame):
    if set(frame) != SCHEMA or frame.empty:
        raise ValueError("Esquema inválido ou planilha vazia.")
    frame = frame.apply(pd.to_numeric, errors="raise")
    values = frame.to_numpy(dtype=float)
    if not (np.isfinite(values).all() and (values == np.floor(values)).all()):
        raise ValueError("O esquema exige inteiros finitos e completos.")
    if (frame.id <= 0).any() or frame.id.duplicated().any():
        raise ValueError("ID ausente, não positivo ou duplicado.")
    if set(frame[TARGET]) != {0, 1}:
        raise ValueError("O evento-alvo deve conter as duas classes 0 e 1.")
    return frame.astype("int64")


def fixture(n=400):
    rng = np.random.default_rng(SEED)
    limit = rng.integers(2, 55, n) * 10_000
    bills = rng.uniform(-0.02, 1.15, (n, 6)) * limit[:, None]
    pays = rng.exponential(8_000, (n, 6))
    status = rng.choice([-2, -1, 0, 1, 2, 3], (n, 6), p=[0.03, 0.07, 0.55, 0.17, 0.15, 0.03])
    y = rng.binomial(1, 0.07 + (status[:, -1] > 0) * 0.32)
    frame = pd.DataFrame(
        {
            "id": np.arange(1, n + 1),
            "limit_bal": limit,
            "sex": rng.integers(1, 3, n),
            "education": rng.integers(1, 5, n),
            "marriage": rng.integers(1, 4, n),
            "age": rng.integers(21, 73, n),
            TARGET: y,
            **dict(zip(BILL, bills.astype(int).T)),
            **dict(zip(PAY, pays.astype(int).T)),
            **dict(zip(STATUS, status.T)),
        }
    )
    return validate(frame)


def split(frame):
    def partition(left, ratio):
        return train_test_split(left, test_size=ratio, stratify=frame.loc[left, TARGET], random_state=SEED)

    remaining, test = partition(frame.index, 0.20)
    development, calibration = partition(remaining, 0.125)
    train, validation = partition(development, 1 / 7)
    sets = {"train": train, "validation": validation, "calibration": calibration, "test": test}
    split_frame = pd.concat(
        [pd.DataFrame({"id": frame.loc[idx, "id"], "split": name}) for name, idx in sets.items()]
    ).sort_values("id")
    assert len(split_frame) == len(frame) and split_frame.id.is_unique
    return split_frame


def monthly(frame):
    return pd.concat(
        [
            pd.DataFrame(
                {
                    "id": frame.id,
                    "month": month,
                    "status": frame[status],
                    "bill": frame[bill],
                    "payment": frame[pay],
                }
            )
            for month, status, bill, pay in zip(MONTHS, STATUS, BILL, PAY, strict=True)
        ],
        ignore_index=True,
    )


def features(frame):
    """All transformations operate on one customer's April–September window."""
    bill, pay, status = (frame[cols].to_numpy(dtype=float) for cols in (BILL, PAY, STATUS))
    limit = frame.limit_bal.to_numpy(dtype=float)
    utilization = bill / np.where(limit > 0, limit, np.nan)[:, None]
    time = np.arange(6) - 2.5
    late = status > 0
    known = np.isfinite(status).all(axis=1)
    run = np.zeros(len(frame))
    longest = run.copy()
    for month in late.T:
        run = np.where(month, run + 1, 0)
        longest = np.maximum(longest, run)
    derived = {
        "util_latest": utilization[:, -1],
        "util_over_80": (utilization > 0.8).mean(axis=1),
        "bill_range": np.ptp(bill, axis=1),
        "bill_window_change": bill[:, -1] - bill[:, 0],
        "zero_pay_months": (pay == 0).sum(axis=1),
        "pay_bill_proxy": pay.sum(axis=1)
        / np.where(bill.clip(0).sum(axis=1) > 0, bill.clip(0).sum(axis=1), np.nan),
        "late_months": late.sum(axis=1),
        "late_fraction": late.mean(axis=1),
        "late_max": np.maximum(status, 0).max(axis=1),
        "late_latest": np.maximum(status[:, -1], 0),
        "late_run_latest": run,
        "late_run_max": longest,
        "months_since_late": np.where(late.any(axis=1), late[:, ::-1].argmax(axis=1), 6),
        "late_change": late[:, 3:].mean(axis=1) - late[:, :3].mean(axis=1),
        "late_transitions": (late[:, :-1] != late[:, 1:]).sum(axis=1),
        "late_recoveries": (late[:, :-1] & ~late[:, 1:]).sum(axis=1),
    }
    derived["util_over_80"] = np.where(np.isfinite(utilization).all(axis=1), derived["util_over_80"], np.nan)
    derived["zero_pay_months"] = np.where(np.isfinite(pay).all(axis=1), derived["zero_pay_months"], np.nan)
    for name in list(derived):
        if name.startswith("late_") or name == "months_since_late":
            derived[name] = np.where(known, derived[name], np.nan)
    for name, matrix in [("util", utilization), ("bill", bill), ("pay", pay)]:
        for label, function in [
            ("mean", np.mean),
            ("median", np.median),
            ("sd", np.std),
            ("max", np.max),
            ("min", np.min),
        ]:
            derived[f"{name}_{label}"] = function(matrix, axis=1)
        derived[f"{name}_trend"] = matrix @ time / (time @ time)
        derived[f"{name}_recent_change"] = matrix[:, -1] - matrix[:, -2]
        derived[f"{name}_half_change"] = matrix[:, 3:].mean(axis=1) - matrix[:, :3].mean(axis=1)
    return pd.concat(
        [frame[[*FIN, *[name for name in DEMO if name in frame]]], pd.DataFrame(derived, index=frame.index)],
        axis=1,
    )


def quality(frame):
    detail = [
        {
            "field": col,
            "missing": int(frame[col].isna().sum()),
            "distinct": int(frame[col].nunique()),
            "min": int(frame[col].min()),
            "max": int(frame[col].max()),
            "negative": int((frame[col] < 0).sum()),
            "zero": int((frame[col] == 0).sum()),
        }
        for col in frame.columns
    ]
    return {
        "fields": detail,
        "duplicate_ids": int(frame.id.duplicated().sum()),
        "duplicate_profiles": int(frame.drop(columns=["id", TARGET]).duplicated().sum()),
        "missing": int(frame.isna().sum().sum()),
        "nonpositive_limit": int((frame.limit_bal <= 0).sum()),
        "negative_bills": int((frame[BILL] < 0).sum().sum()),
        "zero_payments": int((frame[PAY] == 0).sum().sum()),
        "unusual_age": int(((frame.age < 18) | (frame.age > 100)).sum()),
        "categories": {
            col: {str(key): int(value) for key, value in frame[col].value_counts().sort_index().items()}
            for col in [*DEMO[:3], *STATUS, TARGET]
        },
    }


def ingest(profile, path=None):
    if profile == "demo":
        frame = fixture()
        raw, row, xls_hash = frame, None, None
    else:
        if not path:
            raise ValueError("Informe --zip com o arquivo UCI.")
        raw, frame, row, xls_hash = read_zip(path)
        if len(frame) != 30_000:
            raise ValueError(f"São esperados 30.000 registros UCI, encontrados {len(frame)}.")
    bronze, silver = ROOT / "bronze", ROOT / "silver"
    bronze.mkdir(parents=True, exist_ok=True)
    silver.mkdir(parents=True, exist_ok=True)
    raw.astype(str).to_parquet(bronze / "source.parquet", index=False)
    split_frame = split(frame)
    split_frame.to_parquet(silver / "splits.parquet", index=False)
    frame.to_parquet(silver / "clients.parquet", index=False)
    monthly(frame).to_parquet(silver / "monthly.parquet", index=False)
    features(frame).assign(id=frame.id).to_parquet(silver / "features.parquet", index=False)
    manifest = {
        "dataset": "Default of Credit Card Clients" if profile != "demo" else "Fixture sintética",
        "profile": profile,
        "source": URL if path else None,
        "synthetic": profile == "demo",
        "file": Path(path).name if path else None,
        "sha256": hash_file(path) if path else None,
        "xls_sha256": xls_hash,
        "header_row": row,
        "rows": len(frame),
        "monthly_rows": len(frame) * 6,
        "original_features": len(FIN) + len(DEMO),
        "schema": list(raw.columns),
        "period": [MONTHS[0], MONTHS[-1]],
        "currency": "TWD",
        "seed": SEED,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "split_sha256": split_digest(split_frame),
        "clients_sha256": hash_file(silver / "clients.parquet"),
        "splits": {
            name: {"rows": len(group), "prevalence": float(group[TARGET].mean())}
            for name, group in frame.merge(split_frame).groupby("split")
        },
    }
    write_json(bronze / "manifest.json", manifest)
    write_json(silver / "quality.json", quality(frame))
    return manifest
