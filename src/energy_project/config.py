"""Path helpers and project configuration."""

from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
SRC_DIR = PACKAGE_DIR.parent
PROJECT_ROOT = SRC_DIR.parent

DATA_PATH = PROJECT_ROOT / "data" / "raw" / "energy_manufacturing_data.csv"
ARTIFACT_DIR = PROJECT_ROOT / "artifacts"
MODEL_DIR = ARTIFACT_DIR / "models"
FIGURE_DIR = PROJECT_ROOT / "reports" / "figures"
TEMPLATE_DIR = PACKAGE_DIR / "templates"
STATIC_DIR = PACKAGE_DIR / "static"


def ensure_project_dirs() -> None:
    """Create runtime directories used by training and deployment."""

    for path in (ARTIFACT_DIR, MODEL_DIR, FIGURE_DIR):
        path.mkdir(parents=True, exist_ok=True)

