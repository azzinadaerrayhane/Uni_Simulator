
"""
Week 5 - Task 5: Scenario Comparison

Compares each alternative scenario against the base case.
"""

import pandas as pd

from src.week5.common import DATA_DIR, read_csv, save_csv
from src.week5.task2_replications import confidence_interval


INPUT = DATA_DIR / "scenario_metrics.csv"
BASE_SCENARIO = "base"


def main():

    print("\n======================================")
    print(" WEEK 5 - TASK 5: SCENARIO COMPARISON")
    print("======================================\n")

    df = read_csv(
        INPUT,
        ["scenario", "replication", "metric", "value"]
    )

    df["value"] = pd.to_numeric(
        df["value"],
        errors="coerce"
    )

    rows = []

    for metric, metric_df in df.groupby("metric"):

        if BASE_SCENARIO not in set(metric_df["scenario"]):
            raise ValueError(
                f"Metric '{metric}' has no base scenario."
            )

        base_values = metric_df[
            metric_df["scenario"] == BASE_SCENARIO
        ]["value"]

        base_ci = confidence_interval(base_values)

        for scenario, group in metric_df.groupby("scenario"):

            ci = confidence_interval(group["value"])

            difference = (
                ci["mean"] - base_ci["mean"]
                if pd.notna(ci["mean"])
                and pd.notna(base_ci["mean"])
                else None
            )

            percentage_change = (
                (difference / abs(base_ci["mean"])) * 100
                if difference is not None
                and abs(base_ci["mean"]) > 1e-12
                else None
            )

            rows.append({
                "metric": metric,
                "scenario": scenario,
                "replications": ci["replications"],
                "mean": ci["mean"],
                "ci95_lower": ci["ci95_lower"],
                "ci95_upper": ci["ci95_upper"],
                "base_mean": base_ci["mean"],
                "difference_from_base": difference,
                "percentage_change_from_base": percentage_change,
                "base_ci95_lower": base_ci["ci95_lower"],
                "base_ci95_upper": base_ci["ci95_upper"],
            })

    results = pd.DataFrame(rows)

    save_csv(results, "task5_scenario_comparison.csv")

    print("\nScenario comparison completed.")
    print(
        "Compare changes in means and confidence intervals. "
        "Overlapping intervals are descriptive, not a formal test."
    )


if __name__ == "__main__":
    main()
