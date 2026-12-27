"""Task 3: Welch-style warm-up analysis for the cafeteria steady-state experiment."""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from src.week5.common import DATA_DIR, RESULTS_DIR, read_csv, ensure_results_dir, save_csv

INPUT = DATA_DIR / "time_series.csv"
METRIC = "cafeteria_queue_length"
MOVING_AVERAGE_WINDOW = 5  # number of adjacent time observations smoothed

def main():
    df = read_csv(INPUT, ["replication", "time", "metric", "value"])
    df = df[df["metric"] == METRIC].copy()
    if df.empty:
        raise ValueError(f"No rows found for metric='{METRIC}' in {INPUT.name}.")
    df["time"] = pd.to_numeric(df["time"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    pivot = df.pivot_table(index="time", columns="replication", values="value", aggfunc="mean").sort_index()
    grand_mean = pivot.mean(axis=1)
    smooth = grand_mean.rolling(MOVING_AVERAGE_WINDOW, center=True, min_periods=1).mean()
    result = pd.DataFrame({
        "time": grand_mean.index,
        "grand_mean": grand_mean.values,
        "moving_average": smooth.values
    })
    save_csv(result, "task3_welch_warmup_curve.csv")

    ensure_results_dir()
    plt.figure(figsize=(10, 5))
    plt.plot(result["time"], result["grand_mean"], label="Mean across replications")
    plt.plot(result["time"], result["moving_average"], label=f"Moving average ({MOVING_AVERAGE_WINDOW} points)")
    plt.xlabel("Simulation time (minutes)")
    plt.ylabel(METRIC.replace("_", " ").title())
    plt.title("Welch-style warm-up analysis – cafeteria")
    plt.grid(True, alpha=0.3)
    plt.legend()
    path = RESULTS_DIR / "task3_welch_warmup.png"
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Saved: {path}")
    print("Choose warm-up where the smoothed curve becomes reasonably stable; justify the chosen time from this plot.")

if __name__ == "__main__":
    main()
