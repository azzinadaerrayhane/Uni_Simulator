"""Collect a Week 6 time series by observing the existing Week 4 model."""

from __future__ import annotations

import pandas as pd

from src.week4.simulator import Faculty
from src.week6.common import WEEK6_DATA, ensure_week6_dirs


DEFAULT_SEED = 2026


class InstrumentedFaculty(Faculty):
    """Week 4 faculty model with extra queue telemetry, without changing Week 4."""

    def __init__(self, seed: int = DEFAULT_SEED) -> None:
        super().__init__(seed=seed)
        self.week6_records: list[dict[str, float | int]] = []

    def monitor(self, dt: int = 1):
        """Record the existing location counts and both resource queues each minute."""
        while True:
            record: dict[str, float | int] = {
                "time_min": self.env.now,
                "classroom_location_count": self.n["C"],
                "lab_location_count": self.n["L"],
                "lab_computers_in_use": self.labs.count,
                "lab_model_capacity": self.lab_capacity(),
                "library_location_count": self.n["B"],
                "cafeteria_location_count": self.n["F"],
                "outdoor_count": self.n["O"],
                "cafeteria_in_service": self.cafe.count,
            }
            self.week6_records.append(record)

            # Preserve the Week 4 counters used by its utilization metrics.
            self.busy["cafe"] += self.cafe.count * dt
            self.busy["print"] += self.printer.count * dt
            self.busy["labs"] += self.labs.count * dt
            yield self.env.timeout(dt)


def collect_base_day(seed: int = DEFAULT_SEED) -> pd.DataFrame:
    """Run one reproducible base day and save its observed telemetry."""
    ensure_week6_dirs()
    faculty = InstrumentedFaculty(seed=seed).run()
    frame = pd.DataFrame(faculty.week6_records)
    frame.insert(1, "seed", seed)
    frame["data_kind"] = "SIMULATED_FROM_WEEK4_MODEL"
    frame["model_note"] = (
        "One seeded Week 4 model run. Location counts are not room assignments; "
        "amphitheaters are not represented separately. Service queue figures are generated separately from defaults."
    )
    path = WEEK6_DATA / "base_day_time_series.csv"
    frame.to_csv(path, index=False)
    return frame


if __name__ == "__main__":
    data = collect_base_day()
    print(f"Saved {len(data)} simulated time points to {WEEK6_DATA / 'base_day_time_series.csv'}")
