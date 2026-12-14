"""Scientific artifacts, model explanations and financial lab calculations."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial.distance import jensenshannon
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score

from nexus.data import BILL, DEMO, FIN, MONTHS, PAY, ROOT, SEED, STATUS, TARGET, features, write_json
from nexus.model import (
    BAND_EDGES,
    BANDS,
    MODEL_DIR,
    THRESHOLD,
    bootstrap,
    curves,
    evaluations,
    load_inputs,
    load_model,
    risk_band,
    score,
)
from nexus.warehouse import connect

ARTIFACTS = ROOT / "artifacts"


def load_json(path):
    return json.loads(path.read_text())


def records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=12))


def histogram(series, edges, label="bin"):
    counts, _ = np.histogram(series.dropna(), bins=edges)

    def display(value):
        if value == -np.inf:
            return "−∞"
        if value == np.inf:
            return "+∞"
        return f"{value:g}"

    return [
        {label: f"{display(lo)} a {display(hi)}", "count": int(count)}
        for lo, hi, count in zip(edges[:-1], edges[1:], counts)
    ]


def bh(p):
    p = np.asarray(p)
    order = np.argsort(p)
    adjusted = np.empty(len(p))
    adjusted[order] = np.minimum.accumulate((p[order] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    return adjusted.clip(0, 1)


def inference(frame, X):
    combined = X.assign(event=frame[TARGET])
    fields = ["limit_bal", "util_latest", "bill_sd", "pay_half_change", "late_months", "late_latest"]
    rng = np.random.default_rng(SEED)
    tests = []
    for name in fields:
        a = combined.loc[combined.event == 1, name].dropna().to_numpy()
        b = combined.loc[combined.event == 0, name].dropna().to_numpy()
        u, p = stats.mannwhitneyu(a, b, alternative="two-sided")
        difference = np.median(a) - np.median(b)
        draws = [np.median(rng.choice(a, len(a))) - np.median(rng.choice(b, len(b))) for _ in range(180)]
        tests.append(
            {
                "feature": name,
                "n_event": len(a),
                "n_control": len(b),
                "statistic": float(u),
                "p": float(p),
                "rank_biserial": float(2 * u / (len(a) * len(b)) - 1),
                "event_median": float(np.median(a)),
                "control_median": float(np.median(b)),
                "median_delta": float(difference),
                "ci": np.quantile(draws, [0.025, 0.975]).tolist(),
            }
        )
    for test, adjusted in zip(tests, bh([r["p"] for r in tests]), strict=True):
        test["q"] = float(adjusted)
    delay_tests = []
    for month, status in zip(MONTHS, STATUS, strict=True):
        table = pd.crosstab(combined[status] > 0, combined.event)
        if table.shape != (2, 2):
            continue
        chi2, probability, _, expected = stats.chi2_contingency(table, correction=False)
        delay_tests.append(
            {
                "month": month,
                "chi2": chi2,
                "p": probability,
                "cramers_v": float(np.sqrt(chi2 / table.to_numpy().sum())),
                "min_expected": float(expected.min()),
            }
        )
    for test, adjusted in zip(delay_tests, bh([r["p"] for r in delay_tests]), strict=True):
        test["q"] = float(adjusted)
    desc = []
    for name in fields:
        for event, group in combined.groupby("event"):
            col = group[name].dropna()
            desc.append(
                {
                    "feature": name,
                    "event": int(event),
                    "n": len(col),
                    "mean": col.mean(),
                    "median": col.median(),
                    "sd": col.std(),
                    "variance": col.var(),
                    "q05": col.quantile(0.05),
                    "q25": col.quantile(0.25),
                    "q75": col.quantile(0.75),
                    "q95": col.quantile(0.95),
                    "iqr": col.quantile(0.75) - col.quantile(0.25),
                    "skew": col.skew(),
                    "kurtosis": col.kurt(),
                }
            )
    corr = combined[fields + ["event"]].corr(method="spearman")
    return {
        "scope": "Treinamento (clientes independentes)",
        "tests": tests,
        "delay_tests": delay_tests,
        "descriptive": desc,
        "correlation": [{"x": x, "y": y, "value": float(corr.loc[x, y])} for x in corr for y in corr],
    }


def wilson(successes, count):
    ci = stats.binomtest(int(successes), int(count)).proportion_ci(0.95, method="wilson")
    return [ci.low, ci.high]


def risk_relationships(val_frame):
    groups = {
        "utilization": pd.cut(
            val_frame.utilization,
            [-np.inf, 0, 0.2, 0.5, 0.8, 1, np.inf],
            right=False,
            labels=["< 0%", "0 a < 20%", "20 a < 50%", "50 a < 80%", "80 a < 100%", "≥ 100%"],
        ),
        "delay": pd.cut(
            val_frame.late,
            [0, 1, 2, 3, 7],
            right=False,
            labels=["Nenhum", "1 mês", "2 meses", "3 a 6 meses"],
        ),
    }
    result = {}
    for name, keys in groups.items():
        entries = []
        if keys.isna().any():
            keys = keys.cat.add_categories(["Indisponível"]).fillna("Indisponível")
        for label, group in val_frame.groupby(keys, observed=False):
            count = len(group)
            events = group[TARGET].sum()
            entries.append(
                {
                    "label": str(label),
                    "clients": count,
                    "observed": float(events / count) if count else None,
                    "pd": float(group.pd.mean()) if count else None,
                    "ci": wilson(events, count) if count else None,
                    "bands": {band: int((group.risk == band).sum()) for band in BANDS},
                }
            )
        result[name] = entries
    return result


def fair_audit(frame, p, threshold=THRESHOLD):
    audited = frame[[*DEMO, TARGET]].assign(pd=p)
    audited["age"] = pd.cut(
        audited.age, [0, 29, 39, 49, 59, 150], labels=["≤29", "30–39", "40–49", "50–59", "60+"]
    )
    result = []
    gaps = []
    rng = np.random.default_rng(SEED)
    for field in DEMO:
        cells = []
        for group, rows in audited.groupby(field, observed=True):
            n, y, p_group = len(rows), rows[TARGET].to_numpy(), rows.pd.to_numpy()
            positives = y == 1
            negatives = ~positives
            flags = p_group >= threshold
            disclosure = n >= 10
            sufficient = n >= 50 and min(positives.sum(), negatives.sum()) >= 10
            share = float((~flags).mean())
            residual = p_group - y
            calibration_ci = None
            if sufficient:
                means = [rng.choice(residual, n).mean() for _ in range(300)]
                calibration_ci = np.quantile(means, [0.025, 0.975]).tolist()
            item = {
                "attribute": field,
                "group": str(group),
                "n": n,
                "prevalence": float(y.mean()) if disclosure else None,
                "selection": share if disclosure else None,
                "selection_ci": wilson((~flags).sum(), n) if disclosure else None,
                "mean_pd": float(p_group.mean()) if disclosure else None,
                "calibration_gap": float(residual.mean()) if sufficient else None,
                "calibration_ci": calibration_ci,
                "brier": float(np.mean(residual**2)) if disclosure else None,
                "auc": roc_auc_score(y, p_group) if sufficient else None,
                "tpr": float(flags[positives].mean()) if sufficient else None,
                "tpr_ci": wilson((flags & positives).sum(), positives.sum()) if sufficient else None,
                "fpr": float(flags[negatives].mean()) if sufficient else None,
                "fpr_ci": wilson((flags & negatives).sum(), negatives.sum()) if sufficient else None,
                "fnr": float((~flags[positives]).mean()) if sufficient else None,
                "sufficient": bool(sufficient),
            }
            cells.append(item)
        supported = [row for row in cells if row["sufficient"]]
        if len(supported) >= 2:
            gaps.append(
                {
                    "attribute": field,
                    "selection_gap": max(r["selection"] for r in supported)
                    - min(r["selection"] for r in supported),
                    "equal_opportunity_gap": max(r["tpr"] for r in supported)
                    - min(r["tpr"] for r in supported),
                }
            )
        result.extend(cells)
    return {
        "threshold": threshold,
        "scope": "Teste final congelado",
        "groups": result,
        "gaps": gaps,
        "calibration_resamples": 300,
        "seed": SEED,
    }


def explain(credit, frame):
    import shap

    preprocessing, estimator = credit.pipeline.steps[0][1], credit.pipeline.steps[1][1]
    transformed = np.asarray(preprocessing.transform(frame[credit.columns]))
    if estimator.__class__.__name__ == "LogisticRegression":
        reference = np.load(ARTIFACTS / "linear_reference.npy")
        contrib = (transformed - reference) * estimator.coef_[0]
        base = float(estimator.intercept_[0] + reference @ estimator.coef_[0])
        scale = "log-odds"
    else:
        explainer = shap.TreeExplainer(estimator)
        explanation = explainer.shap_values(transformed, check_additivity=False)
        if isinstance(explanation, list):
            contrib = explanation[1]
        elif explanation.ndim == 3:
            contrib = explanation[:, :, 1]
        else:
            contrib = explanation
        base = float(np.atleast_1d(explainer.expected_value)[-1])
        scale = (
            "probabilidade original"
            if estimator.__class__.__name__ == "RandomForestClassifier"
            else "log-odds"
        )
    numeric = preprocessing.transformers_[0][2]
    category = preprocessing.transformers_[1][2]
    original = list(numeric)
    if category:
        enc = preprocessing.named_transformers_["category"].named_steps["onehotencoder"]
        original.extend(name for name, levels in zip(category, enc.categories_, strict=True) for _ in levels)
    return (
        pd.DataFrame(
            {
                name: contrib[:, [i for i, c in enumerate(original) if c == name]].sum(axis=1)
                for name in credit.columns
            }
        ),
        base,
        scale,
    )


def explain_global(credit, X, frame, split):
    reference = X.loc[split["train"]].sample(min(512, len(split["train"])), random_state=SEED)
    if credit.pipeline.steps[1][1].__class__.__name__ == "LogisticRegression":
        processed = credit.pipeline.steps[0][1].transform(reference[credit.columns])
        np.save(ARTIFACTS / "linear_reference.npy", np.asarray(processed).mean(axis=0))
    validation = X.loc[split["validation"]]
    sample = validation.sample(min(220, len(validation)), random_state=SEED)
    contributions, base, scale = explain(credit, sample)
    ranking = contributions.abs().mean().sort_values(ascending=False)
    importance = permutation_importance(
        credit.pipeline,
        validation[credit.columns],
        frame.loc[validation.index, TARGET],
        n_repeats=3,
        scoring="roc_auc",
        random_state=SEED,
        n_jobs=1,
    )
    beeswarm = []
    for name in ranking.index[:8]:
        rank_color = sample[name].rank(pct=True).to_numpy()
        beeswarm.extend(
            {
                "feature": name,
                "contribution": float(x),
                "percentile": float(c),
                "jitter": i % 17 / 17 - 0.5,
            }
            for i, (x, c) in enumerate(zip(contributions[name], rank_color, strict=True))
            if np.isfinite(c)
        )
    dependency = ranking.index[0]
    observed_values = np.sort(sample[dependency].dropna().unique())
    x_values = (
        observed_values
        if len(observed_values) <= 15
        else np.unique(sample[dependency].quantile(np.linspace(0.05, 0.95, 15)))
    )
    dependence = []
    for value in x_values:
        perturbed = sample.assign(**{dependency: value})
        raw = credit.predict(perturbed)[0]
        dependence.append(
            {
                "x": float(value),
                "y": float(raw.mean()),
                **{f"ice{i}": float(raw[i]) for i in range(min(5, len(raw)))},
            }
        )
    return {
        "scale": scale,
        "base": base,
        "scope": "Amostra fixa da validação",
        "rows": len(sample),
        "importance": [{"feature": name, "shap": float(val)} for name, val in ranking.items()],
        "permutation": sorted(
            [
                {"feature": name, "mean": float(mean), "sd": float(sd)}
                for name, mean, sd in zip(
                    credit.columns, importance.importances_mean, importance.importances_std
                )
            ],
            key=lambda r: -r["mean"],
        ),
        "beeswarm": beeswarm,
        "dependence_feature": dependency,
        "dependence": dependence,
    }


def ead_values(frame, method, factor, fixed, cap):
    strategies = {
        "limit": lambda: frame.limit_bal.clip(lower=0).to_numpy() * factor,
        "bill": lambda: frame.bill_amt1.clip(lower=0).to_numpy() * factor,
        "fixed": lambda: np.full(len(frame), fixed),
    }
    return np.minimum(strategies[method](), cap)


def policy(frame, p, threshold, lgd, method, factor, fixed, cap, fp_cost, fn_cost, edges=BAND_EDGES):
    y = frame[TARGET].to_numpy()
    ead = ead_values(frame, method, factor, fixed, cap)

    def calculate(cut):
        accepted = p < cut
        fp, fn = int(((~accepted) & (y == 0)).sum()), int((accepted & (y == 1)).sum())
        return {
            "threshold": float(cut),
            "accepted": int(accepted.sum()),
            "acceptance": float(accepted.mean()),
            "rejection": float((~accepted).mean()),
            "observed": float(y[accepted].mean()) if accepted.any() else None,
            "pd": float(p[accepted].mean()) if accepted.any() else None,
            "el": float((p * lgd * ead)[accepted].sum()),
            "mean_el": float((p * lgd * ead)[accepted].mean()) if accepted.any() else None,
            "fp": fp,
            "fn": fn,
            "cost": fp * fp_cost + fn * fn_cost,
        }

    result = calculate(threshold)
    bands = risk_band(p, edges)
    accepted = p < threshold
    by_band = [
        {"band": name, "el": float((p * lgd * ead)[(bands == name) & (p < threshold)].sum())}
        for name in BANDS
    ]
    return {
        "scope": "Validação histórica · política hipotética",
        **result,
        "by_band": by_band,
        "risk_edges": list(edges),
        "tradeoff": [calculate(cut) for cut in np.linspace(0, 1, 21)],
        "sensitivity": [
            {"lgd": float(loss_rate), "el": float((p * loss_rate * ead)[p < threshold].sum())}
            for loss_rate in np.linspace(0, 1, 11)
        ],
        "ead_sensitivity": [
            {
                "multiplier": float(multiplier),
                "el": float((p * lgd * np.minimum(ead * multiplier, cap))[accepted].sum()),
            }
            for multiplier in np.linspace(0, 2, 11)
        ],
    }


def drift_metric(name, reference, candidate):
    a, b = (np.asarray(arr, dtype=float) for arr in (reference, candidate))
    fa, fb = a[np.isfinite(a)], b[np.isfinite(b)]
    boundaries = np.unique(np.quantile(fa, np.linspace(0, 1, 11)[1:-1]))
    edges = np.r_[-np.inf, boundaries, np.inf]
    ra = np.r_[np.histogram(fa, edges)[0], len(a) - len(fa)] + 0.5
    rb = np.r_[np.histogram(fb, edges)[0], len(b) - len(fb)] + 0.5
    ra, rb = ra / ra.sum(), rb / rb.sum()
    return {
        "feature": name,
        "psi": float(np.sum((rb - ra) * np.log(rb / ra))),
        "js": float(jensenshannon(ra, rb) ** 2),
        "ks": float(stats.ks_2samp(fa, fb).statistic) if len(fb) else None,
        "wasserstein": float(stats.wasserstein_distance(fa, fb)) if len(fb) else None,
        "missing_reference": float(1 - len(fa) / len(a)),
        "missing_candidate": float(1 - len(fb) / len(b)),
        "bins": [
            {
                "bin": "Ausentes" if i == len(ra) - 1 else f"Faixa {i + 1}",
                "reference": float(ref),
                "candidate": float(cand),
            }
            for i, (ref, cand) in enumerate(zip(ra, rb, strict=True))
        ],
    }


def monitoring(credit, reference, candidate, scenario, intensity):
    original_profiles = candidate
    candidate = candidate.copy().astype({field: float for field in FIN})
    if scenario == "utilization":
        candidate[BILL] = candidate[BILL].where(candidate[BILL] <= 0, candidate[BILL] * (1 + intensity))
    elif scenario == "payments":
        candidate[PAY] *= 1 - intensity
    elif scenario == "missing":
        rng = np.random.default_rng(SEED)
        missing_count = round(len(candidate) * intensity)
        for field in PAY:
            selected = rng.choice(candidate.index, size=missing_count, replace=False)
            candidate.loc[selected, field] = np.nan
    elif scenario == "composition":
        size = max(2, int(len(candidate) * (1 - intensity * 0.8)))
        candidate = candidate.nlargest(size, "limit_bal")
    a, b = features(reference), features(candidate)
    pd_a, pd_b = credit.predict(a)[1], credit.predict(b)[1]
    distribution = [drift_metric("score", score(pd_a), score(pd_b))]
    for field in ["limit_bal", "util_latest", "bill_amt1", "pay_amt1", "late_months"]:
        distribution.append(drift_metric(field, a[field], b[field]))
    labeled = scenario == "observed"
    categories = [
        {
            "code": str(code),
            "reference": float((reference.pay_0 == code).mean()),
            "candidate": float((candidate.pay_0 == code).mean()),
        }
        for code in sorted(set(reference.pay_0).union(candidate.pay_0))
    ]
    return {
        "scenario": scenario,
        "labeled": labeled,
        "rows": len(candidate),
        "distributions": distribution,
        "categories": categories,
        "performance": evaluations(original_profiles[TARGET].to_numpy(), pd_b) if labeled else None,
    }


def materialize():
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    frame, X, split = load_inputs()
    credit, manifest = load_model()
    evaluation = load_json(MODEL_DIR / "evaluation.json")
    if evaluation["model_sha256"] != manifest["model_sha256"]:
        raise ValueError("Avaliação incompatível com o modelo congelado.")
    experiments = load_json(MODEL_DIR / "experiments.json")
    train, val, test = (split[k] for k in ("train", "validation", "test"))
    p_val = credit.predict(X.loc[val])[1]
    p_test = credit.predict(X.loc[test])[1]
    val_frame = frame.loc[val].assign(
        pd=p_val,
        score=score(p_val),
        risk=risk_band(p_val),
        utilization=X.loc[val, "util_latest"],
        late=X.loc[val, "late_months"],
    )
    val_frame.to_parquet(ARTIFACTS / "validation_cohort.parquet")
    segments = []
    for name in BANDS:
        group = val_frame[val_frame.risk == name]
        n = int(len(group))
        count = int(group[TARGET].sum())
        segments.append(
            {
                "band": name,
                "clients": n,
                "exposure": int(group.limit_bal.sum()),
                "observed": count / n if n else None,
                "pd": float(group.pd.mean()) if n else None,
                "ci": list(stats.binomtest(count, n).proportion_ci(0.95, method="wilson")) if n else None,
            }
        )
    statistics = inference(frame.loc[train], X.loc[train])
    explanation = explain_global(credit, X, frame, split)
    fairness = fair_audit(frame.loc[test], p_test, manifest["threshold"])
    relationships = risk_relationships(val_frame)
    y_val = frame.loc[val, TARGET].to_numpy()
    validation_intervals = bootstrap(y_val, p_val, evaluation["resamples"])
    drift = monitoring(credit, frame.loc[train], frame.loc[val], "observed", 0)
    simulator = policy(frame.loc[val], p_val, 0.25, 0.45, "limit", 0.5, 50_000, 1_000_000, 500, 5000)
    heatmap = []
    monthly = pd.read_parquet(ROOT / "silver/monthly.parquet")
    for month, group in monthly.groupby("month"):
        for status in [-2, -1, 0, 1, 2, 3]:
            count = int((group.status == status).sum()) if status < 3 else int((group.status >= 3).sum())
            heatmap.append(
                {
                    "month": month,
                    "status": str(status) if status < 3 else "3+",
                    "value": count / len(group),
                    "count": count,
                }
            )
    with connect(read_only=False) as conn:
        portfolio = records(conn.table("mart_credit_portfolio").df())[0]
        monthly_summary = records(conn.table("mart_monthly_behavior").df())
        risk_table = pd.DataFrame([{k: v for k, v in r.items() if k != "ci"} for r in segments])
        report_table = pd.DataFrame(
            [
                {
                    "name": e["name"],
                    "group": e["group"],
                    "scope": "validation",
                    **{k: v for k, v in e["validation"].items() if k != "confusion"},
                }
                for e in experiments
            ]
            + [
                {
                    "name": credit.name,
                    "group": credit.experiment,
                    "scope": "test",
                    **{k: v for k, v in evaluation["metrics"].items() if k != "confusion"},
                }
            ]
        )
        drift_table = pd.DataFrame(
            [{k: v for k, v in r.items() if k != "bins"} for r in drift["distributions"]]
        )
        for mart, table in [
            ("mart_risk_segments", risk_table),
            ("mart_model_evaluation", report_table),
            ("mart_model_monitoring", drift_table),
        ]:
            conn.register("source_mart", table)
            conn.execute(f"create or replace table {mart} as select * from source_mart")
            conn.unregister("source_mart")
        table_count = conn.execute(
            "select count(*) from information_schema.tables where table_schema = 'main'"
        ).fetchone()[0]
    summary = {
        **portfolio,
        "table_count": table_count,
        "mean_pd": float(p_val.mean()),
        "auc": evaluation["metrics"]["roc_auc"],
        "simulation_el": simulator["el"],
        "monthly": monthly_summary,
        "segments": segments,
        "heatmap": heatmap,
        "histograms": {
            "limit": histogram(frame.limit_bal, [0, 50_000, 100_000, 200_000, 300_000, 500_000, np.inf]),
            "bills": histogram(frame.bill_amt1, [-np.inf, 0, 10_000, 50_000, 100_000, 250_000, np.inf]),
            "payments": histogram(frame.pay_amt1, [-np.inf, 1, 3000, 6000, 12000, 25000, np.inf]),
            "utilization": histogram(X.util_latest, [-np.inf, 0, 0.2, 0.4, 0.6, 0.8, 1, np.inf]),
            "pd": histogram(val_frame.pd, [-np.inf, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, np.inf]),
            "score": histogram(val_frame.score, [300, 400, 500, 550, 600, 650, 700, 750, 800, 851]),
        },
    }
    for name, value in {
        "summary": summary,
        "statistics": statistics,
        "explanation": explanation,
        "fairness": fairness,
        "risk_relationships": relationships,
        "monitoring": drift,
        "policy": simulator,
        "validation_metrics": evaluations(y_val, p_val, manifest["threshold"]),
        "validation_curves": curves(y_val, p_val),
        "validation_intervals": validation_intervals,
    }.items():
        write_json(ARTIFACTS / f"{name}.json", value)
    return summary
