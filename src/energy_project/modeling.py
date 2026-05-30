"""Model training, persistence, and prediction helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import f1_score, mean_absolute_error, precision_score, r2_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import MODEL_DIR, ensure_project_dirs
from .features import TARGET_COLUMNS, feature_engineer, split_features_targets

MODEL_BUNDLE_PATH = MODEL_DIR / "energy_model_bundle.joblib"


def _build_preprocessor(feature_frame: pd.DataFrame) -> ColumnTransformer:
    """Create a reusable preprocessing pipeline from a feature frame."""

    numeric_features = list(feature_frame.select_dtypes(include=["number"]).columns)
    categorical_features = [column for column in feature_frame.columns if column not in numeric_features]

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, numeric_features),
            ("categorical", categorical_pipeline, categorical_features),
        ],
        remainder="drop",
        sparse_threshold=0.3,
        verbose_feature_names_out=False,
    )


def _classification_pipeline(feature_frame: pd.DataFrame) -> Pipeline:
    """Build a classifier pipeline for the quality target."""

    return Pipeline(
        steps=[
            ("preprocessor", _build_preprocessor(feature_frame)),
            (
                "model",
                LogisticRegression(
                    max_iter=1500,
                    class_weight="balanced",
                    n_jobs=None,
                ),
            ),
        ]
    )


def _regression_pipeline(feature_frame: pd.DataFrame) -> Pipeline:
    """Build a fast regression pipeline for energy forecasting."""

    return Pipeline(
        steps=[
            ("preprocessor", _build_preprocessor(feature_frame)),
            ("model", Ridge(alpha=1.0)),
        ]
    )


def train_and_save_models(source_frame: pd.DataFrame, destination: Path = MODEL_BUNDLE_PATH) -> dict[str, Any]:
    """Train the three demo models and persist them as a single bundle."""

    ensure_project_dirs()
    feature_frame, target_frame = split_features_targets(source_frame)

    X_train, X_test, y_train, y_test = train_test_split(
        feature_frame,
        target_frame,
        test_size=0.2,
        random_state=42,
    )

    maintenance_model = _regression_pipeline(X_train)
    quality_model = _classification_pipeline(X_train)
    energy_model = _regression_pipeline(X_train)

    maintenance_model.fit(X_train, y_train["maintenance_failure_30d"])
    quality_model.fit(X_train, y_train["quality_defect_flag"])
    energy_model.fit(X_train, y_train["forecast_next_hour_kwh"])

    maintenance_predictions = maintenance_model.predict(X_test)
    quality_prob = quality_model.predict_proba(X_test)[:, 1]
    energy_predictions = energy_model.predict(X_test)

    metrics = {
        "maintenance": {
            "mae": float(mean_absolute_error(y_test["maintenance_failure_30d"], maintenance_predictions)),
            "r2": float(r2_score(y_test["maintenance_failure_30d"], maintenance_predictions)),
            "mean_prediction": float(np.mean(maintenance_predictions)),
        },
        "quality": {
            "roc_auc": float(roc_auc_score(y_test["quality_defect_flag"], quality_prob)),
            "f1": float(f1_score(y_test["quality_defect_flag"], quality_prob >= 0.5)),
            "precision": float(precision_score(y_test["quality_defect_flag"], quality_prob >= 0.5)),
            "recall": float(recall_score(y_test["quality_defect_flag"], quality_prob >= 0.5)),
        },
        "energy": {
            "mae": float(mean_absolute_error(y_test["forecast_next_hour_kwh"], energy_predictions)),
            "mean_prediction": float(np.mean(energy_predictions)),
        },
    }

    bundle = {
        "feature_columns": list(X_train.columns),
        "metrics": metrics,
        "models": {
            "maintenance": maintenance_model,
            "quality": quality_model,
            "energy": energy_model,
        },
    }

    destination.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, destination)
    return metrics


def load_model_bundle(path: Path = MODEL_BUNDLE_PATH) -> dict[str, Any] | None:
    """Load the persisted model bundle when it exists."""

    if not path.exists():
        return None
    return joblib.load(path)


def predict_from_bundle(bundle: dict[str, Any], payload: pd.DataFrame) -> dict[str, float]:
    """Generate model predictions for one or more rows."""

    engineered_frame = feature_engineer(payload)
    feature_frame = engineered_frame[bundle["feature_columns"]]

    maintenance_prediction = bundle["models"]["maintenance"].predict(feature_frame)
    quality_probability = bundle["models"]["quality"].predict_proba(feature_frame)[:, 1]
    energy_prediction = bundle["models"]["energy"].predict(feature_frame)

    return {
        "maintenance_failure_30d": float(max(0.0, min(1.0, maintenance_prediction[0]))),
        "forecast_next_hour_kwh": float(max(0.0, energy_prediction[0])),
        "quality_defect_flag": int(quality_probability[0] >= 0.5),
        "quality_defect_probability": float(quality_probability[0]),
    }
