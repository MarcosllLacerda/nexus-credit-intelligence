"""Model selection, calibration and frozen test evaluation."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from datetime import datetime, timezone

import joblib
import mlflow
from mlflow.exceptions import MlflowException
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from scipy.special import logit
from sklearn import metrics as m
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from nexus.data import DEMO, FIN, ROOT, SEED, TARGET, features, hash_file, read_membership, write_json

THRESHOLD = 0.25
BANDS = ["Baixo", "Moderado", "Alto", "Muito alto"]
BAND_EDGES = [0.12, 0.25, 0.45]
MODEL_DIR = ROOT / "models"


def risk_band(p, edges=BAND_EDGES):
    return np.asarray(BANDS)[np.digitize(p, edges)]


def score(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.clip(600 + 50 / np.log(2) * (np.log((1 - p) / p) - np.log(4)), 300, 850)


def log_odds(p):
    return logit(np.clip(p, 1e-6, 1 - 1e-6))


@dataclass
class CreditModel:
    pipeline: object
    columns: list[str]
    calibrator: object
    method: str
    name: str
    experiment: str

    def predict(self, frame):
        raw = self.pipeline.predict_proba(frame[self.columns])[:, 1]
        return raw, calibrated(self.method, self.calibrator, raw)


def calibration_fit(method, p, y):
    if method == "isotonic":
        return IsotonicRegression(out_of_bounds="clip").fit(p, y)
    if method == "sigmoid":
        return LogisticRegression(C=10).fit(log_odds(p).reshape(-1, 1), y)
    return None


def calibrated(method, model, p):
    if method == "isotonic":
        return model.predict(p)
    if method == "sigmoid":
        return model.predict_proba(log_odds(p).reshape(-1, 1))[:, 1]
    return p


def calibration_oof(p, y, folds):
    for method in ("raw", "sigmoid", "isotonic"):
        oof = np.empty(len(y))
        for train, valid in folds.split(p, y):
            fit = calibration_fit(method, p[train], y[train])
            oof[valid] = calibrated(method, fit, p[valid])
        yield method, oof


def calibrate(p, y, folds):
    comparisons = [
        {"method": method, "brier": m.brier_score_loss(y, oof), "log_loss": m.log_loss(y, oof)}
        for method, oof in calibration_oof(p, y, folds)
    ]
    best = min(comparisons, key=lambda row: row["brier"])["method"]
    return best, calibration_fit(best, p, y), comparisons


def evaluations(y, p, threshold=THRESHOLD):
    pred = p >= threshold
    tn, fp, fn, tp = m.confusion_matrix(y, pred, labels=[0, 1]).ravel()
    fpr, tpr, _ = m.roc_curve(y, p)
    pr, rec, _ = m.precision_recall_curve(y, p)
    area = m.roc_auc_score(y, p)
    return {
        "roc_auc": area,
        "ap": m.average_precision_score(y, p),
        "pr_auc": m.auc(rec, pr),
        "accuracy": m.accuracy_score(y, pred),
        "balanced_accuracy": m.balanced_accuracy_score(y, pred),
        "precision": m.precision_score(y, pred, zero_division=0),
        "recall": m.recall_score(y, pred),
        "specificity": float(tn / (tn + fp)),
        "f1": m.f1_score(y, pred, zero_division=0),
        "f2": m.fbeta_score(y, pred, beta=2, zero_division=0),
        "mcc": m.matthews_corrcoef(y, pred),
        "log_loss": m.log_loss(y, p),
        "brier": m.brier_score_loss(y, p),
        "ks": float(np.max(tpr - fpr)),
        "gini": 2 * area - 1,
        "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
    }


def reliability(y, p):
    """Equal-width bins over [0, 1], including a probability of one in the last bin."""
    bins = np.minimum((p * 10).astype(int), 9)
    points = [
        {"x": float(p[bins == i].mean()), "y": float(y[bins == i].mean()), "count": int((bins == i).sum())}
        for i in np.unique(bins)
    ]
    ece = sum(row["count"] * abs(row["x"] - row["y"]) for row in points) / len(y)
    return bins, points, ece


def curves(y, p):
    fpr, tpr, cut = m.roc_curve(y, p)
    precision, recall, _ = m.precision_recall_curve(y, p)

    def pairs(x, y, a, b):
        idx = np.unique(np.linspace(0, len(x) - 1, min(len(x), 155)).astype(int))
        return [{a: float(x[i]), b: float(y[i])} for i in idx]

    bins, cal, ece = reliability(y, p)
    ordered = np.argsort(-p, kind="stable")
    lift = []
    # Evaluate at the end of tied-score blocks, since tied clients cannot be ranked by score alone.
    ends = np.flatnonzero(np.r_[np.diff(p[ordered]) != 0, True]) + 1
    for i in np.unique(
        ends[np.minimum(np.searchsorted(ends, np.linspace(0, len(y), 21)[1:]), len(ends) - 1)]
    ):
        gain, fraction = y[ordered[:i]].sum() / y.sum(), i / len(y)
        lift.append({"fraction": float(fraction), "gains": float(gain), "lift": float(gain / fraction)})
    finite = np.isfinite(cut)
    histogram = [{"bin": f"{i * 10}–{(i + 1) * 10}%", "count": int((bins == i).sum())} for i in range(10)]
    return {
        "roc": pairs(fpr, tpr, "x", "y"),
        "pr": pairs(recall[::-1], precision[::-1], "x", "y"),
        "ks": pairs(cut[finite][::-1], (tpr - fpr)[finite][::-1], "x", "y"),
        "calibration": cal,
        "lift": lift,
        "distribution": histogram,
        "ece": ece,
    }


def bootstrap(y, p, n, comparator=None):
    results = []
    rng = np.random.default_rng(SEED)
    groups = [np.where(y == label)[0] for label in (0, 1)]
    for _ in range(n):
        ix = np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])
        auc = m.roc_auc_score(y[ix], p[ix])
        results.append(
            [
                auc,
                m.average_precision_score(y[ix], p[ix]),
                m.brier_score_loss(y[ix], p[ix]),
                auc - m.roc_auc_score(y[ix], comparator[ix]) if comparator is not None else 0,
            ]
        )
    names = ["roc_auc", "ap", "brier"] + (["paired_auc_delta"] if comparator is not None else [])
    return {
        name: np.quantile(np.asarray(results)[:, i], [0.025, 0.975]).tolist() for i, name in enumerate(names)
    }


def column_sets(frame):
    derived = [column for column in frame if column not in {*FIN, *DEMO}]
    return {
        "A": [*FIN, *DEMO],
        "B": FIN,
        "C": [*FIN, *derived],
        "D": derived,
        "small": ["limit_bal", "pay_0", "util_latest", "late_months"],
    }


def candidates(profile):
    full = profile == "full"
    trees = 160 if full else 80

    def log(**kwargs):
        return LogisticRegression(max_iter=550, random_state=SEED, **kwargs)

    yield "Dummy prevalência", "B", DummyClassifier(strategy="prior"), False
    yield "Dummy majoritária", "B", DummyClassifier(strategy="most_frequent"), False
    yield "Logística reduzida", "small", log(C=1), True
    for mode in "ABCD":
        yield "Regressão logística", mode, log(C=1), mode != "A"
        yield (
            "Random Forest",
            mode,
            RandomForestClassifier(
                n_estimators=trees, max_depth=9, min_samples_leaf=14, random_state=SEED, n_jobs=2
            ),
            mode != "A",
        )
        yield (
            "XGBoost",
            mode,
            XGBClassifier(
                n_estimators=trees,
                max_depth=3,
                learning_rate=0.065,
                subsample=0.85,
                colsample_bytree=0.85,
                n_jobs=2,
                random_state=SEED,
            ),
            mode != "A",
        )
        yield (
            "LightGBM",
            mode,
            LGBMClassifier(
                n_estimators=trees,
                num_leaves=15,
                learning_rate=0.055,
                min_child_samples=45,
                verbosity=-1,
                n_jobs=2,
                random_state=SEED,
            ),
            mode != "A",
        )
    yield "Logística ponderada", "C", log(C=1, class_weight="balanced"), True
    if profile != "demo":
        yield "Regressão logística regularizada", "C", log(C=0.05), True
        yield (
            "LightGBM (7 folhas)",
            "C",
            LGBMClassifier(
                n_estimators=trees,
                num_leaves=7,
                learning_rate=0.055,
                min_child_samples=45,
                verbosity=-1,
                n_jobs=2,
                random_state=SEED,
            ),
            True,
        )
    if full:
        for weight in (2, 3.5):
            yield (
                f"XGBoost ponderado {weight}",
                "C",
                XGBClassifier(
                    n_estimators=trees,
                    max_depth=3,
                    learning_rate=0.065,
                    scale_pos_weight=weight,
                    n_jobs=2,
                    random_state=SEED,
                ),
                True,
            )


def pipeline(estimator, cols):
    categorical = [c for c in [*STATUS_CATEGORIES, "sex", "education", "marriage"] if c in cols]
    numeric = [c for c in cols if c not in categorical]
    transformations = ColumnTransformer(
        [
            (
                "numeric",
                make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler()),
                numeric,
            ),
            (
                "category",
                make_pipeline(
                    SimpleImputer(strategy="most_frequent"),
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ),
                categorical,
            ),
        ],
        verbose_feature_names_out=False,
    ).set_output(transform="pandas")
    return make_pipeline(transformations, estimator)


STATUS_CATEGORIES = [column for column in FIN if column.startswith("pay_") and "amt" not in column]


def load_inputs(partitions=None):
    manifest = json.loads((ROOT / "bronze/manifest.json").read_text())
    clients_path = ROOT / "silver/clients.parquet"
    if manifest.get("clients_sha256") and hash_file(clients_path) != manifest["clients_sha256"]:
        raise ValueError("A base Silver diverge do manifesto de ingestão.")
    frame = pd.read_parquet(clients_path).set_index("id")
    membership = read_membership(ROOT, frame, manifest)
    if partitions is not None:
        membership = membership[membership["split"].isin(partitions)]
        frame = frame.loc[membership.index]
    subsets = {name: group.index for name, group in membership.groupby("split")}
    return frame, features(frame), subsets


def train(profile):
    frame, X, split = load_inputs(("train", "validation", "calibration"))
    manifest = json.loads((ROOT / "bronze/manifest.json").read_text())
    if profile != manifest["profile"]:
        raise ValueError("O perfil de treino deve corresponder ao da ingestão.")
    X_train, X_val = X.loc[split["train"]], X.loc[split["validation"]]
    y_train, y_val = (frame.loc[split[k], TARGET].to_numpy() for k in ("train", "validation"))
    folds = StratifiedKFold(3 if profile == "demo" else 5, shuffle=True, random_state=SEED)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    registry = ROOT / "mlruns"
    registry.mkdir(exist_ok=True)
    mlflow.set_tracking_uri(registry.as_uri())
    mlflow.set_experiment(f"Nexus {profile}")
    experiments, fitted = [], {}
    all_cols = column_sets(X)
    for name, group, estimator, eligible in candidates(profile):
        started = time.monotonic()
        cols = all_cols[group]
        model = pipeline(estimator, cols)
        cv = cross_validate(
            model,
            X_train[cols],
            y_train,
            cv=folds,
            scoring=["roc_auc", "average_precision", "neg_brier_score"],
            error_score="raise",
        )
        model.fit(X_train[cols], y_train)
        p = model.predict_proba(X_val[cols])[:, 1]
        metrics = evaluations(y_val, p)
        with mlflow.start_run(run_name=f"{name} / {group}") as run:
            mlflow.log_params(
                {
                    "algorithm": name,
                    "feature_set": group,
                    "seed": SEED,
                    "feature_version": "1",
                    "dataset_sha256": manifest["sha256"] or "synthetic",
                    "split_sha256": manifest["split_sha256"],
                    "folds": folds.n_splits,
                    **{k: v for k, v in estimator.get_params().items() if v is not None},
                }
            )
            mlflow.log_metrics({k: v for k, v in metrics.items() if k != "confusion"})
            mlflow.log_metric("cv_auc", float(cv["test_roc_auc"].mean()))
            mlflow.log_metric("fit_seconds", time.monotonic() - started)
            identifier = run.info.run_id
        fitted[identifier] = (model, cols, p)
        experiments.append(
            {
                "id": identifier,
                "name": name,
                "group": group,
                "eligible": eligible,
                "feature_count": len(cols),
                "validation": metrics,
                "cv_auc": float(cv["test_roc_auc"].mean()),
                "cv_auc_sd": float(cv["test_roc_auc"].std()),
                "cv_ap": float(cv["test_average_precision"].mean()),
                "seconds": time.monotonic() - started,
                "params": {
                    k: v
                    for k, v in estimator.get_params().items()
                    if v is not None and not (isinstance(v, float) and np.isnan(v))
                },
                "curves": curves(y_val, p),
            }
        )
        print(f"{name} / {group}: validação AUC {metrics['roc_auc']:.4f}", flush=True)
    # Within 0.002 validation AUC of the best eligible run, prefer Brier, then fewer columns.
    eligible = [exp for exp in experiments if exp["eligible"]]
    best = max(exp["validation"]["roc_auc"] for exp in eligible)
    chosen = min(
        (exp for exp in eligible if exp["validation"]["roc_auc"] >= best - 0.002),
        key=lambda exp: (exp["validation"]["brier"], exp["feature_count"], exp["name"]),
    )
    model, cols, p_val = fitted[chosen["id"]]
    X_cal, y_cal = X.loc[split["calibration"], cols], frame.loc[split["calibration"], TARGET].to_numpy()
    method, calibrator, comparison = calibrate(model.predict_proba(X_cal)[:, 1], y_cal, folds)
    credit = CreditModel(model, list(cols), calibrator, method, chosen["name"], chosen["group"])
    assert not set(cols).intersection({"id", TARGET, *DEMO})
    joblib.dump(credit, MODEL_DIR / "credit.joblib", compress=3)
    model_manifest = {
        "name": chosen["name"],
        "feature_set": chosen["group"],
        "id": chosen["id"],
        "version": "1.0",
        "features": list(cols),
        "input": FIN,
        "calibrator": method,
        "threshold": THRESHOLD,
        "risk_edges": BAND_EDGES,
        "score": {"base": 600, "odds": 4, "pdo": 50},
        "frozen_at": datetime.now(timezone.utc).isoformat(),
        "model_sha256": hash_file(MODEL_DIR / "credit.joblib"),
        "dataset_sha256": manifest["sha256"],
        "split_sha256": manifest["split_sha256"],
        "clients_sha256": manifest.get("clients_sha256"),
        "profile": profile,
        "seed": SEED,
        "calibration_comparison": comparison,
        "selection_rule": "AUC de validação até 0,002 do melhor elegível; menor Brier e menos atributos.",
        "limitations": "Histórico de Taiwan de 2005, horizonte de um mês, uso educacional.",
    }
    write_json(MODEL_DIR / "experiments.json", experiments)
    n_boot = {"demo": 40, "development": 250, "full": 600}[profile]
    baseline = next(exp for exp in experiments if exp["name"] == "Logística reduzida")
    val_ci = bootstrap(y_val, p_val, n_boot, fitted[baseline["id"]][2])
    write_json(MODEL_DIR / "validation.json", {"intervals": val_ci, "resamples": n_boot})
    client = mlflow.MlflowClient()
    for file in ("credit.joblib", "validation.json", "experiments.json"):
        client.log_artifact(chosen["id"], str(MODEL_DIR / file), "frozen")
    registry_name = f"nexus-credit-{profile}"
    try:
        client.get_registered_model(registry_name)
    except MlflowException as error:
        if error.error_code != "RESOURCE_DOES_NOT_EXIST":
            raise
        client.create_registered_model(registry_name)
    version = client.create_model_version(
        registry_name,
        f"runs:/{chosen['id']}/frozen/credit.joblib",
        chosen["id"],
        description="Pipeline e calibrador educacionais congelados antes da avaliação independente.",
    )
    model_manifest["registry"] = {"name": registry_name, "version": version.version}
    write_json(MODEL_DIR / "manifest.json", model_manifest)
    client.log_artifact(chosen["id"], str(MODEL_DIR / "manifest.json"), "frozen")
    return model_manifest


def load_model():
    manifest = json.loads((MODEL_DIR / "manifest.json").read_text())
    data = json.loads((ROOT / "bronze/manifest.json").read_text())
    if (
        manifest["dataset_sha256"] != data["sha256"]
        or manifest["split_sha256"] != data["split_sha256"]
        or manifest["profile"] != data["profile"]
        or (manifest.get("clients_sha256") and manifest["clients_sha256"] != data.get("clients_sha256"))
    ):
        raise ValueError("Modelo incompatível com a ingestão atual.")
    if manifest["model_sha256"] != hash_file(MODEL_DIR / "credit.joblib"):
        raise ValueError("Artefato do modelo divergente do manifesto.")
    return joblib.load(MODEL_DIR / "credit.joblib"), manifest


def evaluate():
    credit, manifest = load_model()
    frame, X, split = load_inputs(("test",))
    idx = split["test"]
    evaluation_path = MODEL_DIR / "evaluation.json"
    if evaluation_path.exists():
        previous = json.loads(evaluation_path.read_text())
        if previous["model_sha256"] == manifest["model_sha256"]:
            if previous["rows"] != len(idx):
                raise ValueError("Avaliação congelada incompatível com o tamanho do teste.")
            return previous
    y = frame.loc[idx, TARGET].to_numpy()
    raw, p = credit.predict(X.loc[idx])
    n_boot = {"demo": 40, "development": 250, "full": 600}[manifest["profile"]]
    outcome = {
        "model_sha256": manifest["model_sha256"],
        "rows": len(idx),
        "prevalence": float(y.mean()),
        "raw": evaluations(y, raw),
        "metrics": evaluations(y, p),
        "curves": curves(y, p),
        "raw_curves": curves(y, raw),
        "intervals": bootstrap(y, p, n_boot),
        "resamples": n_boot,
    }
    for label, preds in (("raw_calibration_fit", raw), ("calibrated_calibration_fit", p)):
        lr = LogisticRegression(C=1000).fit(log_odds(preds).reshape(-1, 1), y)
        outcome[label] = {"intercept": float(lr.intercept_[0]), "slope": float(lr.coef_[0, 0])}
    write_json(evaluation_path, outcome)
    mlflow.set_tracking_uri((ROOT / "mlruns").as_uri())
    mlflow.MlflowClient().log_artifact(manifest["id"], str(MODEL_DIR / "evaluation.json"), "test")
    return outcome
