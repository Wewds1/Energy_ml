"""Integration tests for the FastAPI application."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from fastapi.testclient import TestClient

from energy_project.app import app


def test_health_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_homepage_served() -> None:
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Energy & Manufacturing Demo" in response.text


def test_score_endpoint_returns_expected_fields() -> None:
    payload = {
        "machine_type": "CNC",
        "shift": "Day",
        "production_mode": "Batch",
        "last_maintenance_type": "Preventive",
        "lubricant_quality": "Good",
        "calibration_status": "Calibrated",
        "plant_state": "Texas",
        "asset_age_years": 5,
        "operator_experience_years": 7,
        "ambient_temp_c": 25,
        "ambient_humidity_pct": 55,
        "vibration_mm_s": 2.8,
        "acoustic_db": 76,
        "motor_current_a": 11.5,
        "power_factor": 0.93,
        "voltage_v": 468,
        "throughput_units_hr": 68,
        "cycle_time_sec": 42,
        "downtime_minutes_7d": 35,
        "maintenance_days_ago": 18,
        "oil_temp_c": 68,
        "bearing_temp_c": 66,
        "coolant_temp_c": 34,
        "pressure_bar": 6.3,
        "rpm": 1450,
        "defect_rate_pct": 0.8,
        "scrap_rate_pct": 0.6,
        "rework_rate_pct": 0.8,
        "quality_score": 95,
        "sensor_health_pct": 95,
        "anomaly_count_24h": 1,
        "energy_kwh_hour": 28,
        "energy_baseline_kwh_hr": 24,
    }

    with TestClient(app) as client:
        response = client.post("/api/score", json=payload)

    body = response.json()
    assert response.status_code == 200
    assert set(body) == {
        "maintenance_failure_30d",
        "forecast_next_hour_kwh",
        "quality_defect_flag",
        "overall_risk_score",
        "action_recommendation",
        "reason_codes",
    }
