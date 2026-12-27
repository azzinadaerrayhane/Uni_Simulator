
"""
Week 5 - Task 5: Scenario Simulations

Runs the base case and three alternative scenarios.
Uses the original Week 4 Faculty simulator and LCG.
"""

import numpy as np
import pandas as pd
import simpy

from src.week4.simulator import Faculty, RATES, END
from src.week5.common import DATA_DIR


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

N_REPLICATIONS = 20
BASE_SEED = 8000

SCENARIOS = {
    "base": {
        "arrival_multiplier": 1.0,
        "closed_labs": 0,
        "cafe_counters": 3,
    },
    "more_students": {
        "arrival_multiplier": 1.2,
        "closed_labs": 0,
        "cafe_counters": 3,
    },
    "one_lab_closed": {
        "arrival_multiplier": 1.0,
        "closed_labs": 1,
        "cafe_counters": 3,
    },
    "extra_cafe_counter": {
        "arrival_multiplier": 1.0,
        "closed_labs": 0,
        "cafe_counters": 4,
    },
}


# --------------------------------------------------
# CONFIGURABLE VERSION OF THE WEEK 4 SIMULATOR
# --------------------------------------------------

class ScenarioFaculty(Faculty):

    def __init__(
        self,
        seed,
        arrival_multiplier=1.0,
        closed_labs=0,
        cafe_counters=3,
    ):

        self.closed_labs = closed_labs

        # Keep the original Week 4 initialization and RNG.
        super().__init__(seed=seed)

        # Change only the requested scenario parameters.
        self.arrival_rates = [
            (end, rate * arrival_multiplier)
            for end, rate in RATES
        ]

        self.cafe = simpy.Resource(
            self.env,
            capacity=cafe_counters
        )

        self.cafe_counters = cafe_counters

    def lab_capacity(self):
        """
        Preserve the original session-based capacity,
        subtracting one place if a lab is closed.
        """
        original_capacity = super().lab_capacity()
        return original_capacity - self.closed_labs

    def source(self):
        """
        Same arrival-generation logic as Week 4,
        but using the scenario's arrival rates.
        """
        for end, lam in self.arrival_rates:

            while True:

                gap = self.g.expo(1 / lam)

                if self.env.now + gap >= end:
                    yield self.env.timeout(end - self.env.now)
                    break

                yield self.env.timeout(gap)
                self.env.process(self.student())


# --------------------------------------------------
# RUN ONE REPLICATION
# --------------------------------------------------

def run_replication(scenario_name, settings, replication, seed):

    print(
        f"Scenario: {scenario_name} | "
        f"Replication: {replication}/{N_REPLICATIONS}"
    )

    faculty = ScenarioFaculty(
        seed=seed,
        arrival_multiplier=settings["arrival_multiplier"],
        closed_labs=settings["closed_labs"],
        cafe_counters=settings["cafe_counters"],
    ).run()

    present = faculty.arrived - faculty.left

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

    cafe_util = (
        faculty.busy["cafe"]
        / (settings["cafe_counters"] * faculty.env.now)
    )

    printer_util = faculty.busy["print"] / faculty.env.now

    # Keep the same denominator as Week 4 / Task 2
    # so the metric remains directly comparable.
    lab_util = faculty.busy["labs"] / (90 * faculty.env.now)

    series = np.asarray(faculty.series)

    max_cafe_queue = (
        np.max(series[:, 6])
        if len(series) > 0
        else np.nan
    )

    return {
        "total_arrivals": faculty.arrived,
        "students_present_at_end": present,
        "mean_cafe_wait": cafe_wait,
        "mean_print_wait": print_wait,
        "cafe_utilization": cafe_util,
        "printer_utilization": printer_util,
        "lab_utilization": lab_util,
        "rejected_print_jobs": faculty.rejected,
        "lost_lab_requests": faculty.lab_lost,
        "max_cafe_queue": max_cafe_queue,
    }


# --------------------------------------------------
# RUN ALL SCENARIOS
# --------------------------------------------------

def main():

    print("\n======================================")
    print(" WEEK 5 - TASK 5: SCENARIO SIMULATIONS")
    print("======================================\n")

    records = []

    for scenario_name, settings in SCENARIOS.items():

        print(f"\n--- Running scenario: {scenario_name} ---")

        for replication in range(1, N_REPLICATIONS + 1):

            # Same seed for the same replication number
            # across scenarios.
            seed = BASE_SEED + replication

            metrics = run_replication(
                scenario_name,
                settings,
                replication,
                seed,
            )

            for metric, value in metrics.items():

                records.append({
                    "scenario": scenario_name,
                    "replication": replication,
                    "seed": seed,
                    "metric": metric,
                    "value": value,
                })

    # Save all raw scenario results.
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(records)

    output_path = DATA_DIR / "scenario_metrics.csv"

    df.to_csv(output_path, index=False)

    print("\n======================================")
    print(" SCENARIO SIMULATIONS COMPLETED")
    print("======================================")
    print(f"Saved results: {output_path}")


if __name__ == "__main__":
    main()
