"""Feature engineering utilities shared by training and inference."""

from __future__ import annotations

from typing import Iterable

import numpy as np
import pandas as pd

INPUT_COLUMNS: list[str] = [
    "machine_type",
    "shift",
    "production_mode",
    "last_maintenance_type",
    "lubricant_quality",
    "calibration_status",
    "plant_state",
    "asset_age_years",
    "operator_experience_years",
    "ambient_temp_c",
    "ambient_humidity_pct",
    "vibration_mm_s",
    "acoustic_db",
    "motor_current_a",
    "power_factor",
    "voltage_v",
    "throughput_units_hr",
    "cycle_time_sec",
    "downtime_minutes_7d",
    "maintenance_days_ago",
    "oil_temp_c",
    "bearing_temp_c",
    "coolant_temp_c",
    "pressure_bar",
    "rpm",
    "defect_rate_pct",
    "scrap_rate_pct",
    "rework_rate_pct",
    "quality_score",
    "sensor_health_pct",
    "anomaly_count_24h",
    "energy_kwh_hour",
    "energy_baseline_kwh_hr",
]

CATEGORICAL_COLUMNS: list[str] = [
    "machine_type",
    "shift",
    "production_mode",
    "last_maintenance_type",
    "lubricant_quality",
    "calibration_status",
    "plant_state",
]

NUMERIC_COLUMNS: list[str] = [column for column in INPUT_COLUMNS if column not in CATEGORICAL_COLUMNS]

TARGET_COLUMNS: list[str] = [
    "maintenance_failure_30d",
    "forecast_next_hour_kwh",
    "quality_defect_flag",
]


def normalize_category(value: object) -> str:
    """Normalize text values so the model sees consistent categories."""

    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "unknown"

    text = str(value).strip().lower().replace("_", " ")
    return " ".join(text.split()) or "unknown"


def coerce_numeric(frame: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    """Convert selected columns to numeric values."""

    for column in columns:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame


def feature_engineer(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a feature frame with consistent cleaning and derived signals."""

    engineered = frame.copy()
    engineered = coerce_numeric(engineered, [column for column in NUMERIC_COLUMNS if column in engineered.columns])

    for column in CATEGORICAL_COLUMNS:
        if column in engineered.columns:
            engineered[column] = engineered[column].map(normalize_category)

    engineered["temperature_delta_c"] = engineered["bearing_temp_c"] - engineered["ambient_temp_c"]
    engineered["energy_spread_kwh_hr"] = engineered["energy_kwh_hour"] - engineered["energy_baseline_kwh_hr"]
    engineered["quality_loss_pct"] = (
        engineered["defect_rate_pct"] + engineered["scrap_rate_pct"] + engineered["rework_rate_pct"]
    )
    engineered["load_factor"] = engineered["throughput_units_hr"] / engineered["cycle_time_sec"].clip(lower=1)
    engineered["maintenance_recency"] = 1 / (engineered["maintenance_days_ago"] + 1)
    engineered["sensor_risk_pct"] = 100 - engineered["sensor_health_pct"]

    engineered["vibration_band"] = pd.cut(
        engineered["vibration_mm_s"],
        bins=[-np.inf, 2.5, 4.5, np.inf],
        labels=["low", "medium", "high"],
    ).astype("object")
    engineered["energy_band"] = pd.cut(
        engineered["energy_spread_kwh_hr"],
        bins=[-np.inf, 0.5, 5.0, np.inf],
        labels=["baseline", "elevated", "spike"],
    ).astype("object")

    for column in NUMERIC_COLUMNS:
        engineered[f"{column}_missing"] = engineered[column].isna().astype(int)

    return engineered


def split_features_targets(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split a raw dataframe into engineered features and training targets."""

    feature_frame = feature_engineer(frame[INPUT_COLUMNS])
    target_frame = frame[TARGET_COLUMNS].copy()
    return feature_frame, target_frame

