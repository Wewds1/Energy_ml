"""Train the lightweight demo models from the raw CSV."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import pandas as pd

from energy_project.config import DATA_PATH
from energy_project.modeling import train_and_save_models


def main() -> None:
    """Train the model bundle and print the validation summary."""

    source_frame = pd.read_csv(DATA_PATH)
    metrics = train_and_save_models(source_frame)
    print(metrics)


if __name__ == "__main__":
    main()

