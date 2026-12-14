"""Supplemental diagnostics restricted to training and calibration."""

from itertools import combinations

import mlflow
import numpy as np
from sklearn.base import clone
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold

from nexus.analytics import ARTIFACTS
from nexus.data import ROOT, SEED, TARGET, write_json
from nexus.model import (
    THRESHOLD,
    calibration_oof,
    column_sets,
    evaluations,
    load_inputs,
    load_model,
    pipeline,
    reliability,
)


def balance_indices(y, method, rng):
    if method in {"original", "weighted"}:
        return np.arange(len(y))
    groups = [np.flatnonzero(y == label) for label in (0, 1)]
    if method == "undersample":
        size = min(map(len, groups))
        sampled = [rng.choice(group, size, replace=False) for group in groups]
    elif method == "oversample":
        size = max(map(len, groups))
        sampled = [
            np.concatenate([group, rng.choice(group, size - len(group), replace=True)]) for group in groups
        ]
    else:
        raise ValueError(f"Estratégia de balanceamento desconhecida: {method}")
    return rng.permutation(np.concatenate(sampled))


def summarize(y, p, threshold=THRESHOLD):
    metrics = evaluations(y, p, threshold)
    return {
        **{key: metrics[key] for key in ("roc_auc", "ap", "precision", "recall", "brier", "log_loss")},
        "ece": reliability(y, p)[2],
        "mean_pd": float(p.mean()),
    }


def imbalance_audit(X, y, folds, threshold):
    columns = column_sets(X)["C"]
    results = []
    for method in ("original", "weighted", "undersample", "oversample"):
        estimator = LogisticRegression(
            C=1,
            max_iter=550,
            random_state=SEED,
            class_weight="balanced" if method == "weighted" else None,
        )
        recipe = pipeline(estimator, columns)
        oof = np.empty(len(y))
        auc = []
        for fold, (fit, held_out) in enumerate(folds.split(X, y)):
            indices = fit[balance_indices(y[fit], method, np.random.default_rng(SEED + fold))]
            fitted = clone(recipe).fit(X.iloc[indices][columns], y[indices])
            p = fitted.predict_proba(X.iloc[held_out][columns])[:, 1]
            oof[held_out] = p
            auc.append(summarize(y[held_out], p, threshold)["roc_auc"])
        results.append(
            {
                "method": method,
                **summarize(y, oof, threshold),
                "auc_sd": float(np.std(auc)),
                "thresholds": [
                    {
                        "threshold": cut,
                        **{
                            k: v
                            for k, v in evaluations(y, oof, cut).items()
                            if k in ("precision", "recall", "confusion")
                        },
                    }
                    for cut in (0.15, threshold, 0.35)
                ],
            }
        )
    return results


def fold_importance(credit, X, y, folds):
    columns = credit.columns
    results = []
    for fold, (fit, held_out) in enumerate(folds.split(X, y)):
        fitted = clone(credit.pipeline).fit(X.iloc[fit][columns], y[fit])
        # Keep a seeded, stratified evaluation budget per holdout fold.
        rng = np.random.default_rng(SEED + fold)
        sample = np.sort(
            np.concatenate(
                [
                    rng.choice(group, min(len(group), 600), replace=False)
                    for label in (0, 1)
                    if len(group := held_out[y[held_out] == label])
                ]
            )
        )
        result = permutation_importance(
            fitted,
            X.iloc[sample][columns],
            y[sample],
            scoring="roc_auc",
            n_repeats=2,
            random_state=SEED + fold,
            n_jobs=1,
        )
        results.append(result.importances_mean)
    values = np.asarray(results)
    top = [set(np.argsort(-row, kind="stable")[:10]) for row in values]
    overlap = [len(a & b) / len(a | b) for a, b in combinations(top, 2)]
    return {
        "top_10_jaccard": float(np.mean(overlap)),
        "features": sorted(
            [
                {
                    "feature": name,
                    "mean": float(mean),
                    "sd": float(sd),
                    "top_10_folds": sum(i in group for group in top),
                    "per_fold": values[:, i].tolist(),
                }
                for i, (name, mean, sd) in enumerate(
                    zip(columns, values.mean(axis=0), values.std(axis=0), strict=True)
                )
            ],
            key=lambda row: -row["mean"],
        ),
    }


def redundancy(X):
    numeric = X[column_sets(X)["C"]].drop(columns=[c for c in X if c.startswith("pay_") and c[4:].isdigit()])
    corr = numeric.corr(method="spearman")
    strong = [
        {"left": a, "right": b, "spearman": float(corr.loc[a, b])}
        for a, b in combinations(corr, 2)
        if abs(corr.loc[a, b]) >= 0.95
    ]
    # VIF for a small interpretable numeric subset. Perfect linear redundancy is not a finite VIF.
    subset = numeric[["limit_bal", "util_latest", "late_months", "late_fraction", "bill_sd"]].dropna()
    data = ((subset - subset.mean()) / subset.std()).to_numpy()
    vif = []
    for i, name in enumerate(subset):
        target, predictors = data[:, i], np.delete(data, i, axis=1)
        residual = target - predictors @ np.linalg.lstsq(predictors, target, rcond=None)[0]
        unexplained = (residual @ residual) / (target @ target)
        vif.append({"feature": name, "vif": float(1 / unexplained) if unexplained > 1e-12 else None})
    return {
        "strong_pairs": sorted(strong, key=lambda row: -abs(row["spearman"])),
        "vif": vif,
        "vif_rows": len(subset),
    }


def audit_development():
    credit, manifest = load_model()
    frame, X, split = load_inputs(("train", "calibration"))
    count = 3 if manifest["profile"] == "demo" else 5
    folds = StratifiedKFold(count, shuffle=True, random_state=SEED)
    train, calibration = split["train"], split["calibration"]
    X_train = X.loc[train]
    y_train, y_cal = (frame.loc[index, TARGET].to_numpy() for index in (train, calibration))
    raw = credit.predict(X.loc[calibration])[0]
    result = {
        "model_sha256": manifest["model_sha256"],
        "profile": manifest["profile"],
        "seed": SEED,
        "folds": count,
        "train_rows": len(train),
        "calibration_rows": len(calibration),
        "threshold": manifest["threshold"],
        "prevalence": float(y_train.mean()),
        "imbalance": imbalance_audit(X_train, y_train, folds, manifest["threshold"]),
        "permutation": fold_importance(credit, X_train, y_train, folds),
        "redundancy": redundancy(X_train),
        "calibration": [
            {
                "method": method,
                "metrics": summarize(y_cal, predictions, manifest["threshold"]),
                "curve": reliability(y_cal, predictions)[1],
            }
            for method, predictions in calibration_oof(raw, y_cal, folds)
        ],
    }
    path = ARTIFACTS / "development_audit.json"
    write_json(path, result)
    mlflow.set_tracking_uri((ROOT / "mlruns").as_uri())
    mlflow.MlflowClient().log_artifact(manifest["id"], str(path), "development-audit")
    return result
