"""Local aggregate and educational simulation API."""

from __future__ import annotations

import io
from functools import lru_cache
from os import environ
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator

from nexus.analytics import ARTIFACTS, explain, load_json, monitoring, policy, records
from nexus.data import BILL, FIN, MONTHS, PAY, ROOT, STATUS, TARGET, features
from nexus.model import BAND_EDGES, MODEL_DIR, load_inputs, load_model, risk_band, score
from nexus.warehouse import MARTS, connect

app = FastAPI(
    title="Nexus Credit Intelligence",
    version="1.0.0",
    description="Análise histórica e simulações educacionais em TWD.",
)


def artifact(path):
    try:
        return load_json(path)
    except FileNotFoundError as error:
        raise HTTPException(503, "Artefatos indisponíveis. Execute o pipeline Nexus.") from error


def optional_artifact(path):
    try:
        return load_json(path)
    except FileNotFoundError:
        return None


@lru_cache(maxsize=1)
def model():
    try:
        return load_model()
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(503, "Modelo indisponível ou incompatível com o dataset.") from error


@lru_cache(maxsize=1)
def cohorts():
    model()
    try:
        val = pd.read_parquet(ARTIFACTS / "validation_cohort.parquet")
        frame, _, split = load_inputs(("train", "validation"))
        if not val.index.is_unique or set(val.index) != set(split["validation"]):
            raise ValueError("A coorte de simulação não corresponde à validação.")
    except (FileNotFoundError, ValueError) as error:
        raise HTTPException(503, "Coortes indisponíveis. Execute a etapa publish-data.") from error
    return val, frame.loc[split["train"]]


@app.get("/api/health")
def health():
    ready = all(
        p.is_file()
        for p in (
            ARTIFACTS / "summary.json",
            ROOT / "nexus.duckdb",
            MODEL_DIR / "manifest.json",
            MODEL_DIR / "credit.joblib",
        )
    )
    return {"status": "ok" if ready else "setup_required", "ready": ready}


@app.get("/api/metadata")
def metadata():
    return {"data": artifact(ROOT / "bronze/manifest.json"), "model": artifact(MODEL_DIR / "manifest.json")}


@app.get("/api/summary")
def summary():
    return artifact(ARTIFACTS / "summary.json")


@app.get("/api/monthly")
def monthly_behavior():
    return summary()["monthly"]


@app.get("/api/quality")
def quality():
    return artifact(ROOT / "silver/quality.json")


@app.get("/api/risk")
def risk():
    s = summary()
    return {
        "segments": s["segments"],
        "pd": s["histograms"]["pd"],
        "score": s["histograms"]["score"],
        "statistics": artifact(ARTIFACTS / "statistics.json"),
        "relationships": optional_artifact(ARTIFACTS / "risk_relationships.json"),
    }


@app.get("/api/models")
def models():
    manifest = artifact(MODEL_DIR / "manifest.json")
    evaluation = artifact(MODEL_DIR / "evaluation.json")
    if evaluation["model_sha256"] != manifest["model_sha256"]:
        raise HTTPException(503, "Avaliação incompatível com o modelo congelado.")
    return {
        "experiments": artifact(MODEL_DIR / "experiments.json"),
        "evaluation": evaluation,
        "validation": artifact(MODEL_DIR / "validation.json"),
        "champion_validation": {
            "metrics": artifact(ARTIFACTS / "validation_metrics.json"),
            "curves": artifact(ARTIFACTS / "validation_curves.json"),
            "intervals": optional_artifact(ARTIFACTS / "validation_intervals.json") or {},
        },
    }


@app.get("/api/development-audit")
def development_audit():
    report = artifact(ARTIFACTS / "development_audit.json")
    if report["model_sha256"] != artifact(MODEL_DIR / "manifest.json")["model_sha256"]:
        raise HTTPException(503, "Diagnósticos incompatíveis com o modelo congelado.")
    return report


@app.get("/api/explainability")
def explainability():
    return artifact(ARTIFACTS / "explanation.json")


@app.get("/api/fairness")
def fairness():
    return artifact(ARTIFACTS / "fairness.json")


@app.get("/api/dictionary")
def dictionary():
    return {
        "predictors": FIN,
        "months_for_inputs": MONTHS,
        "monthly_fields": [
            {"month": month, "statement": statement, "payment": payment, "status": status}
            for month, statement, payment, status in zip(MONTHS, BILL, PAY, STATUS, strict=True)
        ],
        "currency": "TWD",
        "target": "default_next_month",
        "statement": "Fatura na data de observação.",
        "payment": "Pagamento registrado no mês; obrigação liquidada desconhecida.",
        "status": "Códigos positivos indicam atraso. -2, -1 e 0 são preservados sem interpretação adicional.",
    }


Band = Literal["Baixo", "Moderado", "Alto", "Muito alto"]


@app.get("/api/portfolio")
def portfolio(
    month: str | None = Query(None, pattern=r"^2005-0[4-9]$"),
    band: Band | None = None,
    page: int = Query(1, ge=1, le=100),
    size: int = Query(6, ge=1, le=50),
    sort: Literal["month", "bills", "payments", "delay_rate"] = "month",
    direction: Literal["asc", "desc"] = "asc",
    download: bool = False,
):
    artifact(ARTIFACTS / "summary.json")
    # ORDER BY identifiers are selected from the Literal allowlist. Filter values are bound parameters.
    with connect() as conn:
        if band is None:
            base = "SELECT * FROM mart_monthly_behavior WHERE (? IS NULL OR month = ?)"
            params = [month, month]
        else:
            base = """SELECT m.month, count(*) clients, sum(m.bill) bills, sum(m.payment) payments,
                    avg(m.delayed::int) delay_rate, avg(m.utilization) mean_utilization
                    FROM fact_monthly_credit_behavior m
                    JOIN read_parquet(?) cohort ON m.id = cohort.id
                    WHERE (? IS NULL OR m.month = ?) AND cohort.risk = ? GROUP BY m.month"""
            params = [str(ARTIFACTS / "validation_cohort.parquet"), month, month, band]
        ordered = f"SELECT * FROM ({base}) ORDER BY {sort} {direction}, month"
        if download:
            csv = conn.execute(ordered, params).df().to_csv(index=False)
            return csv_response(csv, "carteira_mensal.csv")
        total = conn.execute(f"SELECT count(*) FROM ({base})", params).fetchone()[0]
        page_data = conn.execute(ordered + " LIMIT ? OFFSET ?", [*params, size, (page - 1) * size]).df()
    return {
        "items": records(page_data),
        "total": total,
        "page": page,
        "size": size,
        "scope": "Validação · faixa estimada" if band else "Amostra histórica completa",
    }


Amount = Annotated[float, Field(ge=0, le=10_000_000, allow_inf_nan=False)]
Bill = Annotated[float, Field(ge=-1_000_000, le=10_000_000, allow_inf_nan=False)]
Status = Annotated[int, Field(ge=-2, le=9, strict=True)]


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    limit: Amount = Field(gt=0)
    bills: list[Bill] = Field(min_length=6, max_length=6)
    payments: list[Amount] = Field(min_length=6, max_length=6)
    statuses: list[Status] = Field(min_length=6, max_length=6)


@app.post("/api/scoring")
def scoring(payload: Profile):
    credit, manifest = model()
    frame = pd.DataFrame(
        [
            {
                "limit_bal": payload.limit,
                **dict(zip(BILL, payload.bills, strict=True)),
                **dict(zip(PAY, payload.payments, strict=True)),
                **dict(zip(STATUS, payload.statuses, strict=True)),
            }
        ]
    )
    X = features(frame)
    raw, p = credit.predict(X)
    contributions, base, scale = explain(credit, X)
    ranked = contributions.iloc[0].sort_values(key=abs, ascending=False)
    quality_by_field = {r["field"]: r for r in quality()["fields"]}
    alerts = [
        field
        for field in FIN
        if not quality_by_field[field]["min"] <= frame.iloc[0][field] <= quality_by_field[field]["max"]
    ]
    return {
        "raw_pd": float(raw[0]),
        "pd": float(p[0]),
        "risk": str(risk_band(p)[0]),
        "score": float(score(p)[0]),
        "calibrator": manifest["calibrator"],
        "out_of_range": alerts,
        "explanation": {
            "base": base,
            "scale": scale,
            "total": base + float(ranked.sum()),
            "contributions": [{"feature": k, "value": v} for k, v in ranked.items()],
        },
    }


class Policy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    threshold: float = Field(0.25, ge=0, le=1)
    lgd: float = Field(0.45, ge=0, le=1)
    ead: Literal["limit", "bill", "fixed"] = "limit"
    factor: float = Field(0.5, ge=0, le=1)
    fixed: Amount = 50_000
    cap: Amount = 1_000_000
    fp_cost: Amount = 500
    fn_cost: Amount = 5000
    low_edge: float = Field(BAND_EDGES[0], gt=0, lt=1)
    medium_edge: float = Field(BAND_EDGES[1], gt=0, lt=1)
    high_edge: float = Field(BAND_EDGES[2], gt=0, lt=1)

    @model_validator(mode="after")
    def validate_bands(self):
        if not self.low_edge < self.medium_edge < self.high_edge:
            raise ValueError("Os limites das faixas devem ser crescentes.")
        return self


@app.post("/api/policy")
def policy_scenario(payload: Policy):
    val, _ = cohorts()
    return policy(
        val,
        val.pd.to_numpy(),
        payload.threshold,
        payload.lgd,
        payload.ead,
        payload.factor,
        payload.fixed,
        payload.cap,
        payload.fp_cost,
        payload.fn_cost,
        [payload.low_edge, payload.medium_edge, payload.high_edge],
    )


@app.get("/api/monitoring")
def monitoring_scenario(
    scenario: Literal["observed", "utilization", "payments", "missing", "composition"] = "observed",
    intensity: float = Query(0.25, ge=0, le=0.85),
):
    if scenario == "observed":
        return artifact(ARTIFACTS / "monitoring.json")
    val, reference = cohorts()
    return monitoring(model()[0], reference, val, scenario, intensity)


def csv_response(contents, filename):
    return StreamingResponse(
        io.StringIO(contents),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/export/{mart}")
def export(mart: str):
    if mart not in MARTS:
        raise HTTPException(404, "Tabela agregada indisponível.")
    artifact(ARTIFACTS / "summary.json")
    with connect() as conn:
        csv = conn.table(mart).df().to_csv(index=False)
    return csv_response(csv, f"{mart}.csv")


@app.get("/api/models/threshold")
def threshold_explorer(experiment: str | None = None, threshold: float = Query(0.25, ge=0, le=1)):
    # Candidate validation curves are stored as scientific artifacts. Interactive cutoffs use
    # the calibrated champion's validation cohort and never touch the held-out test.
    if experiment and experiment != artifact(MODEL_DIR / "manifest.json")["id"]:
        raise HTTPException(422, "O threshold interativo usa apenas o modelo selecionado na validação.")
    val, _ = cohorts()
    from nexus.model import evaluations

    return evaluations(val[TARGET].to_numpy(), np.asarray(val.pd), threshold)


# The container serves the production bundle and API on the same origin.
if web_root := environ.get("NEXUS_WEB_ROOT"):
    if not (Path(web_root) / "index.html").is_file():
        raise RuntimeError("NEXUS_WEB_ROOT deve apontar para uma compilação válida do frontend.")
    app.mount("/", StaticFiles(directory=web_root, html=True), name="web")
