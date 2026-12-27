"""Task 6: rank input parameters by their association with performance measures."""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from src.week5.common import DATA_DIR, read_csv, save_csv

INPUT = DATA_DIR / "sensitivity_metrics.csv"

def main():
    df = read_csv(INPUT, ["parameter", "level", "replication", "metric", "value"])
    df["level"] = pd.to_numeric(df["level"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    rows = []
    for (metric, parameter), group in df.groupby(["metric", "parameter"]):
        clean = group[["level", "value"]].dropna()
        if clean["level"].nunique() < 2 or len(clean) < 3:
            continue
        rho, p_value = spearmanr(clean["level"], clean["value"])
        means = clean.groupby("level")["value"].mean()
        rows.append({
            "metric": metric,
            "parameter": parameter,
            "levels_tested": int(clean["level"].nunique()),
            "minimum_level_mean": float(means.min()),
            "maximum_level_mean": float(means.max()),
            "absolute_mean_range": float(means.max() - means.min()),
            "spearman_correlation": float(rho),
            "spearman_p_value": float(p_value)
        })
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("Not enough distinct parameter levels and observations for sensitivity analysis.")
    result = result.sort_values(["metric", "absolute_mean_range"], ascending=[True, False])
    save_csv(result, "task6_sensitivity_ranking.csv")
    print("Within each metric, the largest absolute mean range indicates the strongest observed effect over the tested levels.")

if __name__ == "__main__":
    main()
