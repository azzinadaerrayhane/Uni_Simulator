"""Shared helpers for Week 5 analysis scripts."""
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "week5"
RESULTS_DIR = PROJECT_ROOT / "results" / "week5"

def ensure_results_dir():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

def read_csv(path: Path, required_columns):
    if not path.exists():
        raise FileNotFoundError(
            f"Required input not found: {path}\n"
            "See README_WEEK5.md for the expected CSV format."
        )
    df = pd.read_csv(path)
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name} is missing columns: {missing}")
    return df

def save_csv(df, filename):
    ensure_results_dir()
    path = RESULTS_DIR / filename
    df.to_csv(path, index=False)
    print(f"Saved: {path}")
    return path
