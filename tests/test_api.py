import os

import pytest
from fastapi.testclient import TestClient

from nexus.api import app

client = TestClient(app)
PAYLOAD = {
    "limit": 180000,
    "bills": [42000, 45000, 41000, 39000, 36000, 34000],
    "payments": [7200, 8000, 9000, 9000, 9500, 10000],
    "statuses": [0, 0, 0, 0, 0, 0],
}


def test_health_and_request_validation():
    assert client.get("/api/health").status_code == 200
    assert client.post("/api/scoring", json={**PAYLOAD, "limit": 0}).status_code == 422
    assert client.post("/api/scoring", json={**PAYLOAD, "age": 44}).status_code == 422
    assert client.post("/api/scoring", json={**PAYLOAD, "statuses": [0] * 5}).status_code == 422
    assert client.post("/api/policy", json={"lgd": 1.1}).status_code == 422
    assert client.get("/api/portfolio?sort=other").status_code == 422
    assert client.get("/api/export/dim_customer").status_code == 404


@pytest.fixture
def built():
    if not os.getenv("NEXUS_INTEGRATION"):
        pytest.skip("execute o pipeline e defina NEXUS_INTEGRATION=1")
    assert client.get("/api/health").json()["ready"]
    return client


@pytest.mark.integration
def test_marts_pagination_and_export(built):
    summary = built.get("/api/summary").json()
    assert summary["clients"] > 0 and summary["table_count"] == 11
    first = built.get("/api/portfolio?size=2").json()
    second = built.get("/api/portfolio?size=2&page=2").json()
    assert first["total"] == 6 and len(first["items"]) == 2
    assert first["items"][0]["month"] == "2005-04" and second["items"][0]["month"] == "2005-06"
    band = built.get("/api/portfolio?month=2005-09&band=Baixo").json()
    assert band["scope"].startswith("Validação")
    export = built.get("/api/export/mart_monthly_behavior")
    assert "text/csv" in export.headers["content-type"] and "2005-09" in export.text


@pytest.mark.integration
def test_scoring_attribution_policy_and_monitoring(built):
    response = built.post("/api/scoring", json=PAYLOAD)
    assert response.status_code == 200
    value = response.json()
    assert 0 <= value["pd"] <= 1 and 300 <= value["score"] <= 850
    explanation = value["explanation"]
    total = explanation["base"] + sum(item["value"] for item in explanation["contributions"])
    explained = 1 / (1 + __import__("math").exp(-total)) if explanation["scale"] == "log-odds" else total
    assert explained == pytest.approx(value["raw_pd"], abs=2e-4)
    simulation = built.post("/api/policy", json={"threshold": 0}).json()
    assert simulation["accepted"] == 0 and simulation["el"] == 0
    drift = built.get("/api/monitoring?scenario=missing&intensity=.5").json()
    assert drift["labeled"] is False and drift["performance"] is None
    payments = next(row for row in drift["distributions"] if row["feature"] == "pay_amt1")
    assert payments["missing_candidate"] == pytest.approx(0.5, abs=0.5 / drift["rows"])


@pytest.mark.integration
def test_registry_frozen_test_and_experiment_splits(built):
    metadata = built.get("/api/metadata").json()
    manifest = metadata["model"]
    assert set(manifest["features"]).isdisjoint(
        {"id", "sex", "age", "education", "marriage", "default_next_month"}
    )
    models = built.get("/api/models").json()
    assert models["evaluation"]["model_sha256"] == manifest["model_sha256"]
    assert models["evaluation"]["rows"] == metadata["data"]["splits"]["test"]["rows"]
    assert all(not r["eligible"] for r in models["experiments"] if r["group"] == "A")
