"""Task 4: compare simulation confidence intervals with analytical values and measurements."""
import pandas as pd
from src.week5.common import DATA_DIR, read_csv, save_csv
from src.week5.task2_replications import confidence_interval

SIM_INPUT = DATA_DIR / "replication_metrics.csv"
ANALYTICAL_INPUT = DATA_DIR / "analytical_reference.csv"
MEASUREMENTS_INPUT = DATA_DIR / "measurements.csv"

def main():
    sim = read_csv(SIM_INPUT, ["replication", "metric", "value"])
    analytical = read_csv(ANALYTICAL_INPUT, ["metric", "analytical_value"])
    sim["value"] = pd.to_numeric(sim["value"], errors="coerce")
    analytical["analytical_value"] = pd.to_numeric(analytical["analytical_value"], errors="coerce")

    rows = []
    for metric, group in sim.groupby("metric"):
        n, mean, sd, low, high = confidence_interval(group["value"])
        refs = analytical.loc[analytical["metric"] == metric, "analytical_value"]
        if refs.empty or n < 2:
            continue
        ref = float(refs.iloc[0])
        rows.append({
            "metric": metric, "replications": n, "simulation_mean": mean,
            "ci95_lower": low, "ci95_upper": high, "analytical_value": ref,
            "analytical_value_inside_ci95": bool(low <= ref <= high)
        })
    result = pd.DataFrame(rows)
    if result.empty:
        raise ValueError("No matching metrics between replication_metrics.csv and analytical_reference.csv.")
    save_csv(result, "task4_analytical_validation.csv")

    if MEASUREMENTS_INPUT.exists():
        measurements = read_csv(MEASUREMENTS_INPUT, ["metric", "measured_value"])
        measurements["measured_value"] = pd.to_numeric(measurements["measured_value"], errors="coerce")
        comparison = result.merge(measurements, on="metric", how="inner")
        comparison["simulation_minus_measurement"] = comparison["simulation_mean"] - comparison["measured_value"]
        comparison["absolute_difference"] = comparison["simulation_minus_measurement"].abs()
        save_csv(comparison, "task4_measurement_comparison.csv")
    else:
        print(f"Optional measurements file not found; skipped comparison: {MEASUREMENTS_INPUT}")

if __name__ == "__main__":
    main()
