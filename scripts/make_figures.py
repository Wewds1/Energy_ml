"""Generate black-and-white project figures for the README and notebooks."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from energy_project.config import DATA_PATH, FIGURE_DIR, ensure_project_dirs
from energy_project.features import feature_engineer


def _save_plot(path: Path) -> None:
    """Save the current figure with a tidy layout."""

    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()


def main() -> None:
    """Build a small report pack of reusable project figures."""

    ensure_project_dirs()
    frame = pd.read_csv(DATA_PATH)
    engineered = feature_engineer(frame)

    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(8, 4))
    sns.countplot(data=frame, x="maintenance_failure_30d", color="black")
    plt.title("Maintenance Failure Distribution")
    plt.xlabel("Failure flag")
    plt.ylabel("Rows")
    _save_plot(FIGURE_DIR / "maintenance_distribution.png")

    plt.figure(figsize=(8, 4))
    sns.histplot(data=frame, x="forecast_next_hour_kwh", bins=30, color="black")
    plt.title("Next-Hour Energy Forecast Distribution")
    plt.xlabel("kWh")
    plt.ylabel("Rows")
    _save_plot(FIGURE_DIR / "energy_forecast_distribution.png")

    plt.figure(figsize=(8, 4))
    sns.scatterplot(
        data=engineered.sample(1000, random_state=42),
        x="energy_baseline_kwh_hr",
        y="energy_spread_kwh_hr",
        color="black",
        s=18,
        alpha=0.6,
    )
    plt.title("Energy Baseline vs. Energy Spread")
    plt.xlabel("Baseline kWh/hr")
    plt.ylabel("Energy spread kWh/hr")
    _save_plot(FIGURE_DIR / "energy_spread_scatter.png")

    plt.figure(figsize=(8, 4))
    sns.boxplot(data=frame, x="shift", y="quality_score", color="white")
    plt.title("Quality Score by Shift")
    plt.xlabel("Shift")
    plt.ylabel("Quality score")
    _save_plot(FIGURE_DIR / "quality_by_shift.png")


if __name__ == "__main__":
    main()
