"""Task 2: replication summaries, 95% confidence intervals, and precision planning."""
import math
import numpy as np
import pandas as pd
from scipy import stats
from src.week5.common import DATA_DIR, read_csv, save_csv

INPUT = DATA_DIR / "replication_metrics.csv"
TARGET_HALF_WIDTH_RELATIVE = 0.05  # chosen target: CI half-width <= 5% of |mean|

def confidence_interval(values, confidence=0.95):
    x = pd.Series(values).dropna().astype(float).to_numpy()
    n = len(x)
    if n < 2:
        return n, float(np.mean(x)) if n else np.nan, np.nan, np.nan, np.nan
    mean = float(np.mean(x))
    sd = float(np.std(x, ddof=1))
    se = sd / math.sqrt(n)
    critical = float(stats.t.ppf((1 + confidence) / 2, df=n - 1))
    half = critical * se
    return n, mean, sd, mean - half, mean + half

def main():
    df = read_csv(INPUT, ["replication", "metric", "value"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    rows = []
    for metric, group in df.groupby("metric"):
        vals = group["value"].dropna()
        n, mean, sd, low, high = confidence_interval(vals)
        if n >= 2 and mean != 0:
            # Planning approximation using pilot SD and normal critical value.
            z = stats.norm.ppf(0.975)
            required_n = math.ceil((z * sd / (TARGET_HALF_WIDTH_RELATIVE * abs(mean))) ** 2)
            required_n = max(required_n, 2)
        else:
            required_n = np.nan
        rows.append({
            "metric": metric, "replications": n, "mean": mean, "std_dev": sd,
            "ci95_lower": low, "ci95_upper": high,
            "ci95_half_width": (high - low) / 2 if n >= 2 else np.nan,
            "target_relative_half_width": TARGET_HALF_WIDTH_RELATIVE,
            "approx_required_replications": required_n
        })
    save_csv(pd.DataFrame(rows), "task2_replication_confidence_intervals.csv")
    print("Interpret required replications as a pilot-based approximation; rerun after collecting more replications.")

if __name__ == "__main__":
    main()
