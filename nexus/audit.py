"""Verify retained data and exports against the source and the warehouse."""

import json

import pandas as pd

from nexus.data import DEMO, FIN, MONTHS, ROOT, TARGET, features, hash_file, read_membership, read_zip
from nexus.warehouse import MARTS, connect, dbt


def verify_data(archive=None):
    manifest = json.loads((ROOT / "bronze/manifest.json").read_text())
    clients_path = ROOT / "silver/clients.parquet"
    if manifest.get("clients_sha256") and hash_file(clients_path) != manifest["clients_sha256"]:
        raise ValueError("A base Silver diverge do manifesto de ingestão.")
    clients = pd.read_parquet(clients_path)
    if archive is not None:
        if manifest["synthetic"] or hash_file(archive) != manifest["sha256"]:
            raise ValueError("O ZIP não corresponde à ingestão verificada.")
        raw, source, header, xls_hash = read_zip(archive)
        if (header, xls_hash) != (manifest["header_row"], manifest["xls_sha256"]):
            raise ValueError("O XLS não corresponde ao manifesto.")
        pd.testing.assert_frame_equal(raw.astype(str), pd.read_parquet(ROOT / "bronze/source.parquet"))
        pd.testing.assert_frame_equal(source, clients)
    elif not manifest["synthetic"]:
        raise ValueError("Informe --zip para reconciliar a execução real com o arquivo UCI.")
    membership = read_membership(ROOT, clients.set_index("id"), manifest)
    pd.testing.assert_frame_equal(
        features(clients).assign(id=clients.id), pd.read_parquet(ROOT / "silver/features.parquet")
    )
    overlap_counts = clients.join(membership, on="id").groupby([*FIN, *DEMO], dropna=False)["split"].nunique()
    dbt("test")
    with connect() as conn:
        warehouse_months = conn.execute(
            "select id, month, status, bill, payment from fact_monthly_credit_behavior order by month, id"
        ).df()
        silver_months = pd.read_parquet(ROOT / "silver/monthly.parquet").sort_values(["month", "id"])
        pd.testing.assert_frame_equal(warehouse_months, silver_months.reset_index(drop=True))
        if len(warehouse_months) != len(clients) * len(MONTHS):
            raise ValueError("O volume mensal não corresponde à janela por cliente.")
        exports = {}
        for mart in MARTS:
            path = ROOT / "exports" / f"{mart}.csv"
            stored = pd.read_csv(path)
            expected = conn.table(mart).df()
            # Round-trip tolerances cover floating-point CSV parsing, not discrepancies in counts.
            pd.testing.assert_frame_equal(stored, expected, check_dtype=False, rtol=1e-12, atol=1e-12)
            exports[mart] = len(stored)
    return {
        "profile": manifest["profile"],
        "zip_sha256": manifest["sha256"],
        "verified_source": archive is not None,
        "split_sha256": manifest["split_sha256"],
        "clients": len(clients),
        "events": int(clients[TARGET].sum()),
        "monthly_rows": len(warehouse_months),
        "matching_profiles_across_partitions": int((overlap_counts > 1).sum()),
        "exports": exports,
    }
