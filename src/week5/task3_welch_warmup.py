
"""
Week 5 - Task 3: Welch's Method for Warm-up Analysis.

A separate steady-state cafeteria simulation is used.
The experiment starts empty and uses constant arrival
and service rates.

Welch's method is applied to the average queue-length
time series across independent replications.
"""

import numpy as np
import pandas as pd
import simpy
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from src.week5.common import (
    DATA_DIR,
    RESULTS_DIR,
    ensure_results_dir,
    save_csv
)


# --------------------------------------------------
# EXPERIMENT PARAMETERS
# --------------------------------------------------

N_REPLICATIONS = 20

BASE_SEED = 5000

SIMULATION_TIME = 240       # minutes

SAMPLE_INTERVAL = 1         # sample every minute

ARRIVAL_RATE = 2.0          # students per minute

NUMBER_OF_COUNTERS = 3

MEAN_SERVICE_TIME = 1.2     # minutes

MOVING_AVERAGE_WINDOW = 11  # Welch smoothing window


# --------------------------------------------------
# CAFETERIA MODEL
# --------------------------------------------------

class Cafeteria:

    def __init__(self, seed):

        self.env = simpy.Environment()

        self.rng = np.random.default_rng(seed)

        self.counters = simpy.Resource(
            self.env,
            capacity=NUMBER_OF_COUNTERS
        )

        self.queue_series = []

    def customer(self):
        """
        One customer requests a counter,
        receives service and then leaves.
        """

        with self.counters.request() as request:

            yield request

            service_time = self.rng.exponential(
                MEAN_SERVICE_TIME
            )

            yield self.env.timeout(service_time)

    def arrivals(self):
        """
        Generate customers according to a
        Poisson arrival process.
        """

        while True:

            interarrival = self.rng.exponential(
                1 / ARRIVAL_RATE
            )

            yield self.env.timeout(interarrival)

            if self.env.now >= SIMULATION_TIME:
                break

            self.env.process(self.customer())

    def monitor(self):
        """
        Record the number of customers waiting
        in the queue at regular time intervals.
        """

        while self.env.now <= SIMULATION_TIME:

            queue_length = len(self.counters.queue)

            self.queue_series.append({
                "time": self.env.now,
                "queue_length": queue_length
            })

            yield self.env.timeout(SAMPLE_INTERVAL)

    def run(self):

        self.env.process(self.arrivals())

        self.env.process(self.monitor())

        self.env.run(
            until=SIMULATION_TIME + SAMPLE_INTERVAL
        )

        return self.queue_series


# --------------------------------------------------
# RUN INDEPENDENT REPLICATIONS
# --------------------------------------------------

def run_replications():

    print("\n====================================")
    print(" TASK 3 - WELCH WARM-UP ANALYSIS")
    print("====================================")

    records = []

    for replication in range(1, N_REPLICATIONS + 1):

        seed = BASE_SEED + replication

        print(
            f"Running replication "
            f"{replication}/{N_REPLICATIONS}..."
        )

        cafeteria = Cafeteria(seed=seed)

        observations = cafeteria.run()

        for observation in observations:

            records.append({
                "replication": replication,
                "time": observation["time"],
                "metric": "cafeteria_queue_length",
                "value": observation["queue_length"]
            })

    df = pd.DataFrame(records)

    # Save raw time-series observations
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    raw_path = DATA_DIR / "time_series.csv"

    df.to_csv(raw_path, index=False)

    print(f"\nRaw observations saved: {raw_path}")

    return df


# --------------------------------------------------
# WELCH'S METHOD
# --------------------------------------------------

def analyze_welch(df):
    """
    Calculate the average queue length at each time
    across all replications.

    Apply a centered moving average to smooth the
    curve and identify the warm-up period.
    """

    print("\nCalculating Welch's average curve...")

    pivot = df.pivot_table(
        index="time",
        columns="replication",
        values="value",
        aggfunc="mean"
    ).sort_index()

    # Average across independent replications
    grand_mean = pivot.mean(axis=1)

    # Centered moving average
    smooth = grand_mean.rolling(
        window=MOVING_AVERAGE_WINDOW,
        center=True,
        min_periods=1
    ).mean()

    result = pd.DataFrame({
        "time": grand_mean.index,
        "grand_mean": grand_mean.values,
        "moving_average": smooth.values
    })

    # Save Welch results
    save_csv(
        result,
        "task3_welch_warmup_curve.csv"
    )

    return result


# --------------------------------------------------
# ESTIMATE A WARM-UP CANDIDATE
# --------------------------------------------------

def estimate_warmup(result):
    """
    Find a candidate stabilization time.

    The smoothed curve is compared with its final
    20% average. The first interval that remains
    within a 5% tolerance for 10 consecutive
    observations is reported as a candidate.

    The plot must still be inspected before choosing
    the final warm-up period.
    """

    curve = result["moving_average"].to_numpy()

    times = result["time"].to_numpy()

    tail_start = int(len(curve) * 0.80)

    reference = np.mean(curve[tail_start:])

    tolerance = max(abs(reference) * 0.05, 0.1)

    stable = np.abs(curve - reference) <= tolerance

    required_consecutive = 10

    candidate = None

    for i in range(
        len(stable) - required_consecutive + 1
    ):

        if np.all(
            stable[i:i + required_consecutive]
        ):

            candidate = times[i]
            break

    print("\n====================================")
    print(" WARM-UP PERIOD ESTIMATION")
    print("====================================")

    print(f"Final 20% reference mean: {reference:.4f}")
    print(f"Stability tolerance: {tolerance:.4f}")

    if candidate is not None:

        print(
            f"Suggested warm-up candidate: "
            f"{candidate:.0f} minutes"
        )

    else:

        print(
            "No clear stabilization point was found "
            "using the selected criterion."
        )

        print(
            "Inspect the Welch plot and consider "
            "a longer simulation horizon."
        )

    print(
        "\nThe candidate is a numerical aid. "
        "Inspect the graph before selecting "
        "the final warm-up period."
    )


# --------------------------------------------------
# PLOT WELCH CURVE
# --------------------------------------------------

def plot_welch(result):

    ensure_results_dir()

    plt.figure(figsize=(11, 6))

    plt.plot(
        result["time"],
        result["grand_mean"],
        alpha=0.5,
        label="Average queue length"
    )

    plt.plot(
        result["time"],
        result["moving_average"],
        linewidth=2,
        label="Welch moving average"
    )

    plt.xlabel("Simulation time (minutes)")

    plt.ylabel("Average cafeteria queue length")

    plt.title("Welch's Method - Cafeteria Warm-up Analysis")

    plt.grid(True, alpha=0.3)

    plt.legend()

    plt.tight_layout()

    path = RESULTS_DIR / "task3_welch_warmup.png"

    plt.savefig(path, dpi=150)

    plt.close()

    print(f"\nWelch plot saved: {path}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    # Step 1: Run independent cafeteria simulations
    df = run_replications()

    # Step 2: Apply Welch's method
    result = analyze_welch(df)

    # Step 3: Estimate warm-up candidate
    estimate_warmup(result)

    # Step 4: Generate graph
    plot_welch(result)

    print("\n====================================")
    print(" TASK 3 COMPLETED")
    print("====================================")


if __name__ == "__main__":
    main()
