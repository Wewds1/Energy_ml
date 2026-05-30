"""Local entrypoint for the FastAPI application.

The project uses a `src/` layout, so this module adds that directory to
`sys.path` before importing the actual application factory.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from energy_project.app import app  # noqa: E402

