"""Simulate service-only queue traces from the supplied Week 1 defaults.

This event model keeps the cafeteria and printer streams separate from the
faculty entrance process and the Markov movement chain. It tracks queue size,
not customer order, so it does not choose an undocumented printer discipline.
"""

from __future__ import annotations

import pandas as pd

from src.week4.rng import LCG
from src.week6.common import PROJECT_ROOT, WEEK6_DATA, ensure_week6_dirs


DAY_MINUTES = 630
DEFAULT_FILE = PROJECT_ROOT / "data" / "raw" / "faculty_default_data.csv"
DAY_START_MINUTE = 7 * 60 + 30
DAY_END_MINUTE = 18 * 60
DAY_MINUTES = DAY_END_MINUTE - DAY_START_MINUTE


def _parameter(data: pd.DataFrame, category: str, name: str,
               condition: str | None = None) -> float:
    rows = data[(data.category == category) & (data.parameter == name)]
    if condition is not None:
        rows = rows[rows.time_period_or_condition == condition]
    if len(rows) != 1:
        raise ValueError(f"Expected one default for {category}/{name}/{condition}, found {len(rows)}")
    value = float(rows.iloc[0].value)
    if value <= 0:
        raise ValueError(f"Default {category}/{name} must be positive")
    return value


def _clock_to_day_minute(clock: str) -> int:
    hour, minute = (int(value) for value in clock.split(":"))
    return hour * 60 + minute - DAY_START_MINUTE


def load_default_parameters() -> dict[str, float | int]:
    """Read service rates, capacity, and means from the repository default CSV."""
    if not DEFAULT_FILE.is_file():
        raise FileNotFoundError(f"Default parameter file is missing: {DEFAULT_FILE}")
    data = pd.read_csv(DEFAULT_FILE)
    required = {"category", "parameter", "value", "time_period_or_condition"}
    if not required.issubset(data.columns):
        raise ValueError(f"Default CSV is missing columns: {sorted(required.difference(data.columns))}")
    cafe_period = str(data.loc[
        (data.category == "cafeteria") & (data.parameter == "arrival_rate")
        & data.time_period_or_condition.str.match(r"^\d{2}:\d{2}-\d{2}:\d{2}$"),
        "time_period_or_condition",
    ].iloc[0])
    peak_start, peak_end = cafe_period.split("-")
    params: dict[str, float | int] = {
        "cafe_servers": int(_parameter(data, "cafeteria", "counters", "all_day")),
        "cafe_peak_rate": _parameter(data, "cafeteria", "arrival_rate", cafe_period),
        "cafe_offpeak_rate": _parameter(data, "cafeteria", "arrival_rate", f"outside {cafe_period}"),
        "cafe_mean_service": _parameter(data, "cafeteria", "mean_service_time", "all_day"),
        "cafe_peak_start": _clock_to_day_minute(peak_start),
        "cafe_peak_end": _clock_to_day_minute(peak_end),
        "printer_servers": int(_parameter(data, "printing", "printers", "all_day")),
        "printer_rate": _parameter(data, "printing", "arrival_rate", "all_day"),
        "printer_mean_service": _parameter(data, "printing", "mean_service_time", "all_day"),
        "printer_capacity": int(_parameter(data, "printing", "maximum_system_capacity", "all_day")),
    }
    return params


def _rate(service: str, time_min: float, params: dict[str, float | int]) -> float:
    if service == "cafeteria":
        return float(params["cafe_peak_rate"] if int(params["cafe_peak_start"]) <= time_min < int(params["cafe_peak_end"])
                     else params["cafe_offpeak_rate"])
    if service == "printing":
        return float(params["printer_rate"])
    raise ValueError(f"Unknown service: {service}")


def simulate_queue(service: str, seed: int) -> tuple[pd.DataFrame, dict[str, float | int | str]]:
    """Run one CTMC birth-death queue trace with the project's default rates."""
    rng = LCG(seed)
    params = load_default_parameters()
    if service == "cafeteria":
        servers = int(params["cafe_servers"])
        mean_service = float(params["cafe_mean_service"])
        capacity = None
    elif service == "printing":
        servers = int(params["printer_servers"])
        mean_service = float(params["printer_mean_service"])
        capacity = int(params["printer_capacity"])
    else:
        raise ValueError(f"Unknown service: {service}")
    jobs_in_system = 0
    time_min = 0.0
    next_sample = 0
    rows: list[dict[str, float | int | str]] = []
    rejected = 0
    arrivals = 0
    busy_time = 0.0
    queue_area = 0.0
    max_queue = 0

    def record(sample_time: int) -> None:
        active = min(jobs_in_system, servers)
        waiting = max(jobs_in_system - servers, 0)
        rows.append({
            "service": service,
            "time_min": sample_time,
            "system_size": jobs_in_system,
            "queue_length": waiting,
            "in_service": active,
            "arrivals_so_far": arrivals,
            "rejected_so_far": rejected,
            "data_kind": "SIMULATED_FROM_DEFAULT_QUEUE_PARAMETERS",
        })

    while time_min < DAY_MINUTES:
        lam = _rate(service, time_min, params)
        mu = min(jobs_in_system, servers) / mean_service
        total_rate = lam + mu
        event_time = time_min + rng.expo(1 / total_rate)
        next_boundary = DAY_MINUTES
        for boundary in (float(params["cafe_peak_start"]), float(params["cafe_peak_end"])):
            if time_min < boundary < next_boundary:
                next_boundary = boundary
        interval_end = min(event_time, float(next_boundary))
        duration = interval_end - time_min
        queue_area += max(jobs_in_system - servers, 0) * duration
        busy_time += min(jobs_in_system, servers) * duration

        while next_sample <= interval_end and next_sample <= DAY_MINUTES:
            record(next_sample)
            next_sample += 1

        if event_time >= next_boundary:
            time_min = float(next_boundary)
            continue
        if event_time >= DAY_MINUTES:
            time_min = float(DAY_MINUTES)
            break

        time_min = event_time
        if rng.random() < lam / total_rate:
            arrivals += 1
            if capacity is not None and jobs_in_system >= capacity:
                rejected += 1
            else:
                jobs_in_system += 1
                max_queue = max(max_queue, max(jobs_in_system - servers, 0))
        else:
            jobs_in_system -= 1

    if next_sample <= DAY_MINUTES:
        record(DAY_MINUTES)

    trace = pd.DataFrame(rows)
    summary: dict[str, float | int | str] = {
        "service": service,
        "seed": seed,
        "simulation_minutes": DAY_MINUTES,
        "arrivals": arrivals,
        "rejected_arrivals": rejected,
        "mean_queue_length_time_average": queue_area / DAY_MINUTES,
        "maximum_queue_length": max_queue,
        "server_utilization": busy_time / (servers * DAY_MINUTES),
        "mean_waiting_time": "NOT_CALCULATED: queue discipline is not specified",
        "data_kind": "SIMULATED_FROM_DEFAULT_QUEUE_PARAMETERS",
    }
    return trace, summary


def collect_default_service_queues() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate actual one-day default service traces and summary statistics."""
    ensure_week6_dirs()
    cafe_trace, cafe_summary = simulate_queue("cafeteria", seed=6201)
    printer_trace, printer_summary = simulate_queue("printing", seed=6202)
    trace = pd.concat([cafe_trace, printer_trace], ignore_index=True)
    summary = pd.DataFrame([cafe_summary, printer_summary])
    trace.to_csv(WEEK6_DATA / "default_service_queue_time_series.csv", index=False)
    summary.to_csv(WEEK6_DATA / "default_service_queue_summary.csv", index=False)
    return trace, summary


if __name__ == "__main__":
    trace, summary = collect_default_service_queues()
    print(f"Saved {len(trace)} minute samples for the service-only queues.")
    print(summary.to_string(index=False))
