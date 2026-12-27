
"""
Week 5 - Task 6: Sensitivity Experiments

Tests the effect of:
1. Student arrival rate
2. Number of cafeteria counters
3. Available lab capacity

Uses the original Week 4 Faculty model and LCG.
"""

import numpy as np
import pandas as pd
import simpy

from src.week4.simulator import Faculty, RATES, SESSIONS, END
from src.week5.common import DATA_DIR


# --------------------------------------------------
# EXPERIMENT CONFIGURATION
# --------------------------------------------------

N_REPLICATIONS = 20
BASE_SEED = 9000

PARAMETERS = {
    "student_arrival_rate": [0.8, 1.0, 1.2],
    "cafe_counters": [2, 3, 4],
    "lab_capacity": [0.8, 1.0, 1.2],
}


# --------------------------------------------------
# SENSITIVITY VERSION OF FACULTY SIMULATOR
# --------------------------------------------------

class SensitivityFaculty(Faculty):

    def __init__(
        self,
        seed,
        arrival_multiplier=1.0,
        cafe_counters=3,
        lab_multiplier=1.0,
    ):

        self.lab_multiplier = lab_multiplier

        super().__init__(seed=seed)

        self.arrival_rates = [
            (end, rate * arrival_multiplier)
            for end, rate in RATES
        ]

        self.cafe = simpy.Resource(
            self.env,
            capacity=cafe_counters
        )

        self.cafe_counters = cafe_counters

        # Total available lab capacity-time, integrated
        # over the simulated day.
        self.lab_capacity_time = 0.0

    def lab_capacity(self):

        original_capacity = (
            60 if any(
                start <= self.env.now < end
                for start, end in SESSIONS
            )
            else 90
        )

        return max(
            1,
            round(original_capacity * self.lab_multiplier)
        )

    def source(self):

        for end, lam in self.arrival_rates:

            while True:

                gap = self.g.expo(1 / lam)

                if self.env.now + gap >= end:
                    yield self.env.timeout(end - self.env.now)
                    break

                yield self.env.timeout(gap)
                self.env.process(self.student())

    def monitor(self, dt=1):

        while True:

            self.series.append(
                [self.env.now]
                + [self.n[k] for k in "CLBFO"]
                + [len(self.cafe.queue)]
            )

            for name, resource in [
                ("cafe", self.cafe),
                ("print", self.printer),
                ("labs", self.labs),
            ]:
                self.busy[name] += resource.count * dt

            self.lab_capacity_time += (
                self.lab_capacity() * dt
            )

            yield self.env.timeout(dt)


# --------------------------------------------------
# RUN ONE REPLICATION
# --------------------------------------------------

def run_replication(parameter, level, replication, seed):

    settings = {
        "arrival_multiplier": 1.0,
        "cafe_counters": 3,
        "lab_multiplier": 1.0,
    }

    if parameter == "student_arrival_rate":
        settings["arrival_multiplier"] = level

    elif parameter == "cafe_counters":
        settings["cafe_counters"] = int(level)

    elif parameter == "lab_capacity":
        settings["lab_multiplier"] = level

    faculty = SensitivityFaculty(
        seed=seed,
        **settings
    ).run()

    cafe_wait = (
        np.mean(faculty.waits["cafe"])
        if faculty.waits["cafe"]
        else np.nan
    )

    lab_utilization = (
        faculty.busy["labs"] / faculty.lab_capacity_time
        if faculty.lab_capacity_time > 0
        else np.nan
    )

    return {
        "mean_cafe_wait": cafe_wait,
        "lab_utilization": lab_utilization,
    }


# --------------------------------------------------
# RUN ALL SENSITIVITY EXPERIMENTS
# --------------------------------------------------

def main():

    print("\n======================================")
    print(" WEEK 5 - TASK 6: SENSITIVITY ANALYSIS")
    print("======================================")

    records = []

    total_experiments = sum(
        len(levels) for levels in PARAMETERS.values()
    ) * N_REPLICATIONS

    completed = 0

    for parameter, levels in PARAMETERS.items():

        print(f"\nTesting parameter: {parameter}")

        for level in levels:

            print(f"\n  Testing level: {level}")

            for replication in range(1, N_REPLICATIONS + 1):

                seed = BASE_SEED + replication

                metrics = run_replication(
                    parameter,
                    level,
                    replication,
                    seed,
                )

                for metric, value in metrics.items():

                    records.append({
                        "parameter": parameter,
                        "level": level,
                        "replication": replication,
                        "seed": seed,
                        "metric": metric,
                        "value": value,
                    })

                completed += 1

                if completed % 10 == 0:
                    print(
                        f"  Progress: "
                        f"{completed}/{total_experiments}"
                    )

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(records)

    output_path = DATA_DIR / "sensitivity_metrics.csv"

    df.to_csv(output_path, index=False)

    print("\n======================================")
    print(" SENSITIVITY EXPERIMENTS COMPLETED")
    print("======================================")

    print(f"Saved results: {output_path}")


if __name__ == "__main__":
    main()
