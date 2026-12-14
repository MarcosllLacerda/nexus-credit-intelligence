"""DuckDB and dbt orchestration."""

import os
import subprocess
import sys
from pathlib import Path

import duckdb

from nexus.data import ROOT

PROJECT = Path(__file__).resolve().parents[1]
MARTS = [
    "mart_credit_portfolio",
    "mart_monthly_behavior",
    "mart_data_quality",
    "mart_risk_segments",
    "mart_model_evaluation",
    "mart_model_monitoring",
]


def dbt(command):
    env = dict(os.environ, NEXUS_RUNTIME=ROOT.as_posix(), DBT_SEND_ANONYMOUS_USAGE_STATS="false")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "dbt.cli.main",
            command,
            "--project-dir",
            str(PROJECT / "warehouse"),
            "--profiles-dir",
            str(PROJECT / "warehouse"),
        ],
        env=env,
        check=True,
    )


def build():
    dbt("build")


def connect(read_only=True):
    return duckdb.connect(
        str(ROOT / "nexus.duckdb"), read_only=read_only, config={"threads": 2, "memory_limit": "2GB"}
    )


def export():
    target = ROOT / "exports"
    target.mkdir(parents=True, exist_ok=True)
    with connect() as conn:
        for mart in MARTS:
            conn.table(mart).df().to_csv(target / f"{mart}.csv", index=False)
