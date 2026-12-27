
"""
Week 5 - Task 2: Independent Replications,
95% Confidence Intervals and Precision Planning.

This script runs 20 independent replications of the
Week 4 faculty simulator and analyzes the results.
"""

import math
import numpy as np
import pandas as pd
from scipy import stats

from src.week4.simulator import Faculty
from src.week5.common import DATA_DIR, RESULTS_DIR, ensure_results_dir


# --------------------------------------------------
# EXPERIMENT CONFIGURATION
# --------------------------------------------------

N_REPLICATIONS = 20
BASE_SEED = 2026

CONFIDENCE_LEVEL = 0.95

# Chosen precision: confidence interval half-width
# should be no more than 5% of the estimated mean.
TARGET_RELATIVE_HALF_WIDTH = 0.05


# --------------------------------------------------
# RUN ONE SIMULATION
# --------------------------------------------------

def run_replication(replication, seed):
    """
    Run one complete faculty day and collect its metrics.
    """

    print(
        f"Running replication {replication}/{N_REPLICATIONS} "
        f"(seed={seed})..."
    )

    faculty = Faculty(seed=seed).run()

    # Number of students still present at simulation end
    present = faculty.arrived - faculty.left

    # Mean waiting times
    cafe_wait = (
        np.mean(faculty.waits["cafe"])
        if faculty.waits["cafe"]
        else np.nan
    )

    print_wait = (
        np.mean(faculty.waits["print"])
        if faculty.waits["print"]
        else np.nan
    )

    # Resource utilization
    cafe_util = faculty.busy["cafe"] / (3 * faculty.env.now)

    printer_util = faculty.busy["print"] / faculty.env.now

    lab_util = faculty.busy["labs"] / (90 * faculty.env.now)

    # Maximum cafeteria queue
    series = np.asarray(faculty.series)

    max_cafe_queue = (
        np.max(series[:, 6])
        if len(series) > 0
        else np.nan
    )

    # Collect actual simulation results
    metrics = {
        "total_arrivals": faculty.arrived,
        "students_present_at_end": present,
        "mean_cafe_wait": cafe_wait,
        "mean_print_wait": print_wait,
        "cafe_utilization": cafe_util,
        "printer_utilization": printer_util,
        "lab_utilization": lab_util,
        "rejected_print_jobs": faculty.rejected,
        "lost_lab_requests": faculty.lab_lost,
        "max_cafe_queue": max_cafe_queue
    }

    return metrics


# --------------------------------------------------
# RUN INDEPENDENT REPLICATIONS
# --------------------------------------------------

def run_experiment():
    """
    Run 20 independent replications and save their metrics.
    """

    print("\n======================================")
    print(" WEEK 5 - TASK 2: REPLICATIONS")
    print("======================================\n")

    records = []

    for replication in range(1, N_REPLICATIONS + 1):

        # Each replication receives a different seed
        seed = BASE_SEED + replication

        metrics = run_replication(replication, seed)

        for metric, value in metrics.items():

            records.append({
                "replication": replication,
                "seed": seed,
                "metric": metric,
                "value": value
            })

    # Save raw replication results
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(records)

    output_path = DATA_DIR / "replication_metrics.csv"

    df.to_csv(output_path, index=False)

    print("\nAll replications completed!")
    print(f"Saved raw results: {output_path}")

    return df


# --------------------------------------------------
# CONFIDENCE INTERVAL
# --------------------------------------------------

def confidence_interval(values):
    """
    Calculate the Student's t confidence interval
    for the mean of independent replications.
    """

    values = pd.Series(values).dropna().astype(float).to_numpy()

    n = len(values)

    if n < 2:
        return {
            "replications": n,
            "mean": np.mean(values) if n else np.nan,
            "std_dev": np.nan,
            "ci95_lower": np.nan,
            "ci95_upper": np.nan,
            "ci95_half_width": np.nan
        }

    mean = np.mean(values)

    sd = np.std(values, ddof=1)

    standard_error = sd / math.sqrt(n)

    critical_value = stats.t.ppf(
        (1 + CONFIDENCE_LEVEL) / 2,
        df=n - 1
    )

    half_width = critical_value * standard_error

    return {
        "replications": n,
        "mean": mean,
        "std_dev": sd,
        "ci95_lower": mean - half_width,
        "ci95_upper": mean + half_width,
        "ci95_half_width": half_width
    }


# --------------------------------------------------
# REQUIRED NUMBER OF REPLICATIONS
# --------------------------------------------------

def required_replications(sd, mean):
    """
    Estimate the number of replications needed to reach
    the chosen relative confidence interval precision.

    Uses the pilot standard deviation and iterates
    with the Student's t critical value.
    """

    if not np.isfinite(sd) or not np.isfinite(mean):
        return np.nan

    if sd == 0:
        return 2

    if abs(mean) < 1e-12:
        return np.nan

    target_half_width = (
        TARGET_RELATIVE_HALF_WIDTH * abs(mean)
    )

    # Initial estimate using the normal approximation
    n = max(
        2,
        math.ceil(
            (stats.norm.ppf(0.975) * sd / target_half_width) ** 2
        )
    )

    # Refine using the Student's t distribution
    while True:

        critical = stats.t.ppf(
            0.975,
            df=n - 1
        )

        half_width = critical * sd / math.sqrt(n)

        if half_width <= target_half_width:
            break

        n += 1

    return n


# --------------------------------------------------
# ANALYZE ALL REPLICATIONS
# --------------------------------------------------

def analyze_replications(df):
    """
    Calculate confidence intervals and precision
    requirements for every performance metric.
    """

    print("\n======================================")
    print(" CONFIDENCE INTERVAL ANALYSIS")
    print("======================================\n")

    results = []

    for metric, group in df.groupby("metric"):

        values = group["value"].dropna()

        ci = confidence_interval(values)

        required_n = required_replications(
            ci["std_dev"],
            ci["mean"]
        )

        row = {
            "metric": metric,
            **ci,
            "target_relative_half_width": TARGET_RELATIVE_HALF_WIDTH,
            "approx_required_replications": required_n
        }

        results.append(row)

        print(f"\nMetric: {metric}")
        print(f"Replications: {ci['replications']}")
        print(f"Mean: {ci['mean']:.4f}")
        print(f"Standard deviation: {ci['std_dev']:.4f}")
        print(
            f"95% CI: "
            f"[{ci['ci95_lower']:.4f}, "
            f"{ci['ci95_upper']:.4f}]"
        )
        print(f"CI half-width: {ci['ci95_half_width']:.4f}")
        print(f"Required replications: {required_n}")

    # Save confidence interval results
    results_df = pd.DataFrame(results)

    ensure_results_dir()

    output_path = (
        RESULTS_DIR / "task2_replication_confidence_intervals.csv"
    )

    results_df.to_csv(output_path, index=False)

    print("\n======================================")
    print(" ANALYSIS COMPLETED")
    print("======================================")

    print(f"Saved confidence intervals: {output_path}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    # Step 1: Run 20 independent simulations
    df = run_experiment()

    # Step 2: Analyze the results
    analyze_replications(df)


if __name__ == "__main__":
    main()
