"""Shared paths and validation helpers for Week 6 outputs."""

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
WEEK5_DATA = PROJECT_ROOT / "data" / "processed" / "week5"
WEEK6_DATA = PROJECT_ROOT / "data" / "processed" / "week6"
WEEK6_FIGURES = PROJECT_ROOT / "results" / "figures" / "week6"
WEEK6_DOCS = PROJECT_ROOT / "docs" / "week6"


def ensure_week6_dirs() -> None:
    """Create only Week 6 output directories."""
    for path in (WEEK6_DATA, WEEK6_FIGURES, WEEK6_DOCS):
        path.mkdir(parents=True, exist_ok=True)


def read_csv(path: Path, required_columns: set[str]) -> pd.DataFrame:
    """Read a CSV and fail early when the expected schema is absent."""
    if not path.is_file():
        raise FileNotFoundError(f"Required input is missing: {path}")
    frame = pd.read_csv(path)
    missing = required_columns.difference(frame.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")
    if frame.empty:
        raise ValueError(f"{path.name} contains no data rows")
    return frame


def validate_finite(frame: pd.DataFrame, columns: set[str], name: str) -> None:
    """Reject non-numeric or non-finite values in selected columns."""
    for column in columns:
        values = pd.to_numeric(frame[column], errors="coerce").to_numpy()
        if not np.isfinite(values).all():
            raise ValueError(f"{name}.{column} contains missing or non-finite values")
