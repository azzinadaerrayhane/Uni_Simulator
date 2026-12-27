"""Task 5: compare at least three scenarios against the base case."""
import pandas as pd
from src.week5.common import DATA_DIR, read_csv, save_csv
from src.week5.task2_replications import confidence_interval

INPUT = DATA_DIR / "scenario_metrics.csv"
BASE_SCENARIO = "base"

def main():
    df = read_csv(INPUT, ["scenario", "replication", "metric", "value"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    rows = []
    for metric, metric_df in df.groupby("metric"):
        if BASE_SCENARIO not in set(metric_df["scenario"]):
            raise ValueError(f"Metric '{metric}' has no '{BASE_SCENARIO}' scenario.")
        base = metric_df[metric_df["scenario"] == BASE_SCENARIO]["value"].dropna()
        bn, bm, bsd, blo, bhi = confidence_interval(base)
        for scenario, group in metric_df.groupby("scenario"):
            n, mean, sd, low, high = confidence_interval(group["value"])
            rows.append({
                "metric": metric, "scenario": scenario, "replications": n,
                "mean": mean, "ci95_lower": low, "ci95_upper": high,
                "base_mean": bm, "difference_from_base": mean - bm if pd.notna(mean) and pd.notna(bm) else None,
                "base_ci95_lower": blo, "base_ci95_upper": bhi
            })
    save_csv(pd.DataFrame(rows), "task5_scenario_comparison.csv")
    print("Compare effect size and uncertainty; overlapping CIs are a descriptive warning, not a formal paired test.")

if __name__ == "__main__":
    main()
