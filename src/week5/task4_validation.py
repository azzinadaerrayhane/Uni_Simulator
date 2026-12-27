
"""
Week 5 - Task 4: Validation

Compare SimPy queue simulations with the analytical
results calculated in Week 3.

Cafeteria: M/M/3
Printer: M/M/1/10

20 independent replications are used to calculate
95% confidence intervals.
"""

import numpy as np
import pandas as pd
import simpy
from scipy import stats

from src.week3.week3 import mmc, mm1k
from src.week5.common import DATA_DIR, save_csv


# --------------------------------------------------
# PARAMETERS
# --------------------------------------------------

N_REPLICATIONS = 20
BASE_SEED = 7000

WARMUP_TIME = 1000
OBSERVATION_TIME = 5000

# --------------------------------------------------
# ANALYTICAL RESULTS FROM WEEK 3
# --------------------------------------------------

def get_analytical_results():

    cafe = mmc(
        lam=2.0,
        mu=1 / 1.2,
        c=3
    )

    printer = mm1k(
        lam=0.4,
        mu=0.5,
        K=10
    )

    return {
        "cafeteria_mean_wait": cafe["wq"],
        "cafeteria_mean_system_time": cafe["w"],

        "printer_rejection_probability": printer["pK"],
        "printer_throughput": printer["X"],
        "printer_mean_system_time": printer["W"],
        "printer_mean_wait": printer["W"] - 1 / 0.5
    }


# --------------------------------------------------
# CAFETERIA SIMULATION: M/M/3
# --------------------------------------------------

class CafeValidation:

    def __init__(self, seed):

        self.env = simpy.Environment()
        self.rng = np.random.default_rng(seed)

        self.counter = simpy.Resource(
            self.env,
            capacity=3
        )

        self.waits = []
        self.system_times = []

        self.end_time = WARMUP_TIME + OBSERVATION_TIME

    def customer(self, arrival_time):

        with self.counter.request() as request:

            yield request

            wait = self.env.now - arrival_time

            service_time = self.rng.exponential(1.2)

            yield self.env.timeout(service_time)

            system_time = self.env.now - arrival_time

            # Ignore customers arriving during warm-up
            if arrival_time >= WARMUP_TIME:

                self.waits.append(wait)
                self.system_times.append(system_time)

    def arrivals(self):

        while True:

            gap = self.rng.exponential(1 / 2.0)

            yield self.env.timeout(gap)

            if self.env.now >= self.end_time:
                break

            self.env.process(
                self.customer(self.env.now)
            )

    def run(self):

        self.env.process(self.arrivals())
        self.env.run()

        return {
            "cafeteria_mean_wait": np.mean(self.waits),
            "cafeteria_mean_system_time": np.mean(
                self.system_times
            )
        }


# --------------------------------------------------
# PRINTER SIMULATION: M/M/1/10
# --------------------------------------------------

class PrinterValidation:

    def __init__(self, seed):

        self.env = simpy.Environment()
        self.rng = np.random.default_rng(seed)

        self.printer = simpy.Resource(
            self.env,
            capacity=1
        )

        self.K = 10
        self.in_system = 0

        self.end_time = WARMUP_TIME + OBSERVATION_TIME

        self.arrivals_observed = 0
        self.rejected = 0

        self.waits = []
        self.system_times = []

    def job(self, arrival_time):

        with self.printer.request() as request:

            yield request

            wait = self.env.now - arrival_time

            service_time = self.rng.exponential(2.0)

            yield self.env.timeout(service_time)

            system_time = self.env.now - arrival_time

            self.in_system -= 1

            # Collect statistics only after warm-up
            if arrival_time >= WARMUP_TIME:

                self.waits.append(wait)
                self.system_times.append(system_time)

    def arrivals(self):

        while True:

            gap = self.rng.exponential(1 / 0.4)

            yield self.env.timeout(gap)

            if self.env.now >= self.end_time:
                break

            observed = self.env.now >= WARMUP_TIME

            if observed:
                self.arrivals_observed += 1

            # Capacity includes waiting and service
            if self.in_system >= self.K:

                if observed:
                    self.rejected += 1

                continue

            self.in_system += 1

            self.env.process(
                self.job(self.env.now)
            )

    def run(self):

        self.env.process(self.arrivals())
        self.env.run()

        accepted = self.arrivals_observed - self.rejected

        return {
            "printer_rejection_probability":
                self.rejected / self.arrivals_observed,

            "printer_throughput":
                accepted / OBSERVATION_TIME,

            "printer_mean_wait":
                np.mean(self.waits),

            "printer_mean_system_time":
                np.mean(self.system_times)
        }


# --------------------------------------------------
# RUN 20 INDEPENDENT REPLICATIONS
# --------------------------------------------------

def run_replications():

    print("\n========== TASK 4: VALIDATION ==========")

    records = []

    for rep in range(1, N_REPLICATIONS + 1):

        seed = BASE_SEED + rep

        print(f"Replication {rep}/{N_REPLICATIONS}")

        cafe = CafeValidation(seed).run()

        printer = PrinterValidation(seed + 10000).run()

        metrics = {**cafe, **printer}

        for metric, value in metrics.items():

            records.append({
                "replication": rep,
                "metric": metric,
                "value": value
            })

    df = pd.DataFrame(records)

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    path = DATA_DIR / "validation_replications.csv"

    df.to_csv(path, index=False)

    print(f"\nRaw results saved: {path}")

    return df


# --------------------------------------------------
# CALCULATE 95% CONFIDENCE INTERVAL
# --------------------------------------------------

def calculate_ci(values):

    values = np.asarray(values, dtype=float)

    n = len(values)

    mean = np.mean(values)
    sd = np.std(values, ddof=1)

    margin = (
        stats.t.ppf(0.975, n - 1)
        * sd / np.sqrt(n)
    )

    return mean, mean - margin, mean + margin


# --------------------------------------------------
# VALIDATION COMPARISON
# --------------------------------------------------

def validate(df):

    analytical = get_analytical_results()

    rows = []

    print("\n========== VALIDATION RESULTS ==========")

    for metric, theoretical_value in analytical.items():

        values = df.loc[
            df["metric"] == metric,
            "value"
        ].to_numpy()

        mean, lower, upper = calculate_ci(values)

        inside = lower <= theoretical_value <= upper

        rows.append({
            "metric": metric,
            "simulation_mean": mean,
            "ci95_lower": lower,
            "ci95_upper": upper,
            "analytical_value": theoretical_value,
            "analytical_value_inside_ci95": inside
        })

        print(f"\nMetric: {metric}")
        print(f"Simulation mean: {mean:.5f}")
        print(f"Analytical value: {theoretical_value:.5f}")
        print(f"95% CI: [{lower:.5f}, {upper:.5f}]")
        print(f"Analytical value inside CI: {inside}")

    result = pd.DataFrame(rows)

    save_csv(
        result,
        "task4_analytical_validation.csv"
    )

    return result


# --------------------------------------------------
# OPTIONAL WEEK 1 MEASUREMENT COMPARISON
# --------------------------------------------------

def compare_week1(validation):

    measurements_path = DATA_DIR / "measurements.csv"

    if not measurements_path.exists():

        print(
            "\nNo Week 1 measurements.csv found."
        )

        print(
            "Week 1 measurement comparison skipped. "
            "No measurements have been invented."
        )

        return

    measurements = pd.read_csv(measurements_path)

    required = {"metric", "measured_value"}

    if not required.issubset(measurements.columns):
        raise ValueError(
            "measurements.csv must contain "
            "'metric' and 'measured_value'."
        )

    comparison = validation.merge(
        measurements,
        on="metric",
        how="inner"
    )

    comparison["simulation_minus_measurement"] = (
        comparison["simulation_mean"]
        - comparison["measured_value"]
    )

    comparison["absolute_difference"] = (
        comparison["simulation_minus_measurement"].abs()
    )

    save_csv(
        comparison,
        "task4_measurement_comparison.csv"
    )


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    df = run_replications()

    validation = validate(df)

    compare_week1(validation)

    print("\n========== TASK 4 COMPLETED ==========")


if __name__ == "__main__":
    main()
