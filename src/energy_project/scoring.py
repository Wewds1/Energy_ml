"""Scoring logic used by the API and tests."""

from __future__ import annotations

from typing import Any, Mapping

import pandas as pd

from .features import feature_engineer
from .modeling import predict_from_bundle


def _payload_to_frame(payload: Mapping[str, Any]) -> pd.DataFrame:
    """Convert an API payload into a single-row dataframe."""

    return pd.DataFrame([payload])


def _fallback_predictions(frame: pd.DataFrame) -> dict[str, float]:
    """Provide deterministic predictions when trained artifacts are absent."""

    row = frame.iloc[0]
    failure_penalty = 0.0
    failure_penalty += max(0, row["vibration_mm_s"] - 4.0) * 4.2
    failure_penalty += max(0, row["acoustic_db"] - 84) * 0.7
    failure_penalty += max(0, row["bearing_temp_c"] - 76) * 1.1
    failure_penalty += max(0, row["oil_temp_c"] - 88) * 0.9
    failure_penalty += max(0, row["motor_current_a"] - 18) * 0.5
    failure_penalty += max(0, 0.84 - row["power_factor"]) * 65
    failure_penalty += max(0, 18 - row["sensor_health_pct"]) * 1.1
    failure_penalty += max(0, 21 - row["maintenance_days_ago"]) * 0.7
    failure_penalty += max(0, row["downtime_minutes_7d"] - 120) * 0.18
    failure_penalty += max(0, row["asset_age_years"] - 7) * 1.5
    failure_penalty += max(0, row["defect_rate_pct"] - 2.2) * 4.5
    failure_penalty += max(0, row["scrap_rate_pct"] - 1.8) * 3.2
    failure_penalty += max(0, row["rework_rate_pct"] - 2.5) * 2.4
    failure_penalty += row["anomaly_count_24h"] * 1.8

    maintenance_probability = 1 / (1 + pow(2.718281828, -((failure_penalty - 18) / 4.5)))
    energy_prediction = float(
        max(
            5,
            min(
                240,
                row["energy_baseline_kwh_hr"]
                + max(0, row["ambient_temp_c"] - 26) * 0.6
                + max(0, row["ambient_humidity_pct"] - 72) * 0.15
                + max(0, 0.9 - row["power_factor"]) * 20
                + max(0, row["motor_current_a"] - 15) * 0.4
                + max(0, row["cycle_time_sec"] - 72) * 0.08,
            ),
        )
    )

    quality_probability = 1.0 if (
        row["defect_rate_pct"] > 2.5
        or row["scrap_rate_pct"] > 2.0
        or row["quality_score"] < 84
        or row["sensor_health_pct"] < 85
    ) else 0.0

    return {
        "maintenance_failure_30d": float(maintenance_probability),
        "forecast_next_hour_kwh": float(energy_prediction),
        "quality_defect_flag": int(quality_probability >= 0.5),
        "quality_defect_probability": float(quality_probability),
    }


def build_reason_codes(frame: pd.DataFrame, prediction: dict[str, float]) -> list[str]:
    """Produce short, explainable reason codes for the response payload."""

    row = frame.iloc[0]

    if prediction["maintenance_failure_30d"] >= 0.65:
        reason_1 = "VIBRATION_HIGH"
    elif row["power_factor"] < 0.85:
        reason_1 = "POWER_FACTOR_LOW"
    else:
        reason_1 = "SENSOR_HEALTH_LOW"

    if prediction["quality_defect_flag"] == 1:
        reason_2 = "DEFECT_RATE_HIGH"
    elif prediction["forecast_next_hour_kwh"] > row["energy_baseline_kwh_hr"] + 5:
        reason_2 = "ENERGY_SPIKE"
    else:
        reason_2 = "MAINT_OVERDUE"

    return [reason_1, reason_2]


def build_action_recommendation(frame: pd.DataFrame, prediction: dict[str, float]) -> str:
    """Translate model outputs into a human-readable action label."""

    if prediction["maintenance_failure_30d"] >= 0.72:
        return "Immediate Maintenance"
    if prediction["maintenance_failure_30d"] >= 0.48:
        return "Inspect Within 7 Days"
    if prediction["quality_defect_flag"] == 1:
        return "Quality Review"
    return "Normal"


def score_asset(payload: Mapping[str, Any], bundle: dict[str, Any] | None = None) -> dict[str, Any]:
    """Score one asset payload using trained models when available."""

    frame = feature_engineer(_payload_to_frame(payload))
    prediction = predict_from_bundle(bundle, frame) if bundle is not None else _fallback_predictions(frame)

    energy_delta = max(0.0, prediction["forecast_next_hour_kwh"] - float(frame.iloc[0]["energy_baseline_kwh_hr"]))
    quality_pressure = float(prediction["quality_defect_flag"])

    overall_risk = (
        prediction["maintenance_failure_30d"] * 52
        + quality_pressure * 22
        + energy_delta * 1.8
        + max(0.0, float(frame.iloc[0]["sensor_risk_pct"]) - 15) * 0.25
        + max(0.0, float(frame.iloc[0]["vibration_mm_s"]) - 3.0) * 1.4
    )
    overall_risk = max(0.0, min(100.0, overall_risk))

    return {
        "maintenance_failure_30d": round(float(prediction["maintenance_failure_30d"]), 4),
        "forecast_next_hour_kwh": round(float(prediction["forecast_next_hour_kwh"]), 2),
        "quality_defect_flag": int(prediction["quality_defect_flag"]),
        "overall_risk_score": round(overall_risk, 1),
        "action_recommendation": build_action_recommendation(frame, prediction),
        "reason_codes": build_reason_codes(frame, prediction),
    }

