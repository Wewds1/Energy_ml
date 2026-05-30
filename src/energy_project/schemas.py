"""Request and response schemas for the demo API."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class AssetInput(BaseModel):
    """Input payload accepted by the scoring endpoint."""

    model_config = ConfigDict(extra="forbid")

    machine_type: str = Field(default="CNC")
    shift: str = Field(default="Day")
    production_mode: str = Field(default="Batch")
    last_maintenance_type: str = Field(default="Preventive")
    lubricant_quality: str = Field(default="Good")
    calibration_status: str = Field(default="Calibrated")
    plant_state: str = Field(default="Texas")
    asset_age_years: float = Field(default=5.0, ge=0)
    operator_experience_years: float = Field(default=7.0, ge=0)
    ambient_temp_c: float = Field(default=25.0)
    ambient_humidity_pct: float = Field(default=55.0, ge=0, le=100)
    vibration_mm_s: float = Field(default=2.8, ge=0)
    acoustic_db: float = Field(default=76.0, ge=0)
    motor_current_a: float = Field(default=11.5, ge=0)
    power_factor: float = Field(default=0.93, ge=0, le=1)
    voltage_v: float = Field(default=468.0, ge=0)
    throughput_units_hr: float = Field(default=68.0, ge=0)
    cycle_time_sec: float = Field(default=42.0, ge=0)
    downtime_minutes_7d: float = Field(default=35.0, ge=0)
    maintenance_days_ago: float = Field(default=18.0, ge=0)
    oil_temp_c: float = Field(default=68.0)
    bearing_temp_c: float = Field(default=66.0)
    coolant_temp_c: float = Field(default=34.0)
    pressure_bar: float = Field(default=6.3, ge=0)
    rpm: float = Field(default=1450.0, ge=0)
    defect_rate_pct: float = Field(default=0.8, ge=0)
    scrap_rate_pct: float = Field(default=0.6, ge=0)
    rework_rate_pct: float = Field(default=0.8, ge=0)
    quality_score: float = Field(default=95.0, ge=0, le=100)
    sensor_health_pct: float = Field(default=95.0, ge=0, le=100)
    anomaly_count_24h: float = Field(default=1.0, ge=0)
    energy_kwh_hour: float = Field(default=28.0, ge=0)
    energy_baseline_kwh_hr: float = Field(default=24.0, ge=0)

