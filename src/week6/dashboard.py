"""Build an evidence-based Week 6 HTML dashboard and Matplotlib figures."""

from __future__ import annotations

import argparse
import html
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import t

from src.week6.common import (
    WEEK5_DATA,
    WEEK6_DATA,
    WEEK6_DOCS,
    WEEK6_FIGURES,
    ensure_week6_dirs,
    read_csv,
    validate_finite,
)


SCENARIOS_FILE = WEEK5_DATA / "scenario_metrics.csv"
TIME_SERIES_FILE = WEEK6_DATA / "base_day_time_series.csv"
NOMINAL_CLASSROOM_SEATS = 12 * 40
LIBRARY_SEATS = 80


def confidence_intervals(frame: pd.DataFrame, level: float = 0.95) -> pd.DataFrame:
    """Calculate Student-t intervals from the Week 5 independent replications."""
    required = {"scenario", "replication", "metric", "value"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Scenario data is missing columns: {sorted(missing)}")
    if not 0 < level < 1:
        raise ValueError("Confidence level must be between zero and one")

    rows: list[dict[str, float | int | str]] = []
    for (scenario, metric), group in frame.groupby(["scenario", "metric"], sort=True):
        values = pd.to_numeric(group["value"], errors="coerce").dropna().to_numpy(float)
        if len(values) < 2:
            raise ValueError(f"Need at least two replications for {scenario}/{metric}")
        mean = float(np.mean(values))
        sd = float(np.std(values, ddof=1))
        half = float(t.ppf((1 + level) / 2, len(values) - 1) * sd / np.sqrt(len(values)))
        rows.append({
            "scenario": str(scenario),
            "metric": str(metric),
            "replications": int(len(values)),
            "mean": mean,
            "sample_standard_deviation": sd,
            "confidence_level": level,
            "ci_lower": mean - half,
            "ci_upper": mean + half,
            "ci_half_width": half,
            "data_kind": "SIMULATED_WEEK5_INDEPENDENT_REPLICATIONS",
        })
    return pd.DataFrame(rows)


def plot_room_occupation(series: pd.DataFrame) -> Path:
    """Plot available location counts against nominal capacity references."""
    validate_finite(
        series,
        {"time_min", "classroom_location_count", "lab_location_count",
         "lab_computers_in_use",
         "lab_model_capacity", "library_location_count", "cafeteria_location_count",
         "cafeteria_in_service"},
        "Week 6 base-day time series",
    )
    hours = 7.5 + series["time_min"].to_numpy(float) / 60
    fig, axes = plt.subplots(2, 3, figsize=(14, 8), sharex=True)
    panels = [
        ("classroom_location_count", "Students in classroom state", NOMINAL_CLASSROOM_SEATS,
         "Location count; no room assignment or capacity enforcement"),
        ("lab_computers_in_use", "Computers in use in labs", None,
         "Resource count; admission threshold varies with session state"),
        ("library_location_count", "Students in library state", LIBRARY_SEATS,
         "Location count; library capacity is not enforced"),
        ("cafeteria_location_count", "Students in cafeteria state", None,
         "People in the location state; not counter occupancy"),
    ]
    for ax, (column, title, nominal_capacity, note) in zip(axes.flat, panels):
        ax.plot(hours, series[column], color="#1769aa", linewidth=1.5, label="Simulated count")
        if nominal_capacity is not None:
            ax.axhline(nominal_capacity, color="#b13b2e", linestyle="--", label=f"Nominal capacity: {nominal_capacity}")
        if column == "lab_computers_in_use":
            ax.plot(hours, series["lab_model_capacity"], color="#b13b2e", linestyle="--", label="Model admission threshold")
        ax.set_title(title)
        ax.set_ylabel("Students")
        ax.grid(True, alpha=0.25)
        ax.legend(fontsize=8, loc="upper right")

    cafe_ax = axes.flat[4]
    cafe_ax.plot(hours, series["cafeteria_in_service"], color="#25855a", label="Counters busy")
    cafe_ax.axhline(3, color="#b13b2e", linestyle="--", label="3 counters")
    cafe_ax.set_title("Cafeteria counter use")
    cafe_ax.set_ylabel("Busy counters")
    cafe_ax.set_xlabel("Clock time")
    cafe_ax.grid(True, alpha=0.25)
    cafe_ax.legend(fontsize=8)

    axes.flat[5].axis("off")
    axes.flat[5].text(
        0.05, 0.82, "Amphitheaters", fontsize=13, weight="bold",
        transform=axes.flat[5].transAxes,
    )
    axes.flat[5].text(
        0.05, 0.62,
        "Not represented as a separate location in the Week 4 simulator.\n"
        "No amphitheater occupancy or occupancy percentage is available.",
        fontsize=10, transform=axes.flat[5].transAxes, va="top", wrap=True,
    )
    for ax in axes[1, :2]:
        ax.set_xlabel("Clock time")
    fig.suptitle("One simulated base day: modelled location counts and capacity references", fontsize=15)
    fig.text(
        0.5, 0.01,
        "Seed 2026. Classroom and library lines are nominal references, not enforced occupancy limits. "
        "Physical room assignment and separate amphitheater counts are absent in Week 4.",
        ha="center", fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    output = WEEK6_FIGURES / "room_occupation.png"
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return output


def plot_queues(series: pd.DataFrame) -> Path:
    """Plot default service-only queue traces over the full working day."""
    required = {"service", "time_min", "queue_length"}
    missing = required.difference(series.columns)
    if missing:
        raise ValueError(f"Queue time series is missing columns: {sorted(missing)}")
    validate_finite(series, {"time_min", "queue_length"}, "Week 6 queue time series")
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    for ax, column, title, color in [
        (axes[0], "cafeteria", "Cafeteria queue", "#1769aa"),
        (axes[1], "printing", "Printing queue", "#b36b00"),
    ]:
        subset = series[series["service"] == column]
        hours = 7.5 + subset["time_min"].to_numpy(float) / 60
        ax.step(hours, subset["queue_length"], where="post", color=color, linewidth=1.2)
        ax.set_title(title)
        ax.set_ylabel("Jobs/students waiting")
        ax.grid(True, alpha=0.25)
    axes[1].set_xlabel("Clock time")
    fig.suptitle("Default service-only queue traces over one working day", fontsize=14)
    fig.tight_layout()
    output = WEEK6_FIGURES / "queue_evolution.png"
    fig.savefig(output, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return output


def plot_metric_intervals(intervals: pd.DataFrame) -> list[Path]:
    """Create readable scenario interval charts, one unit-consistent group at a time."""
    groups = {
        "wait_times": ["mean_cafe_wait", "mean_print_wait"],
        "resource_utilization": ["cafe_utilization", "printer_utilization", "lab_utilization"],
        "end_of_day_and_losses": ["total_arrivals", "students_present_at_end", "rejected_print_jobs", "lost_lab_requests"],
        "cafeteria_queue": ["max_cafe_queue"],
    }
    outputs: list[Path] = []
    for file_stem, metrics in groups.items():
        subset = intervals[intervals["metric"].isin(metrics)]
        if subset.empty:
            continue
        fig, ax = plt.subplots(figsize=(10, max(4, 0.7 * len(metrics))))
        scenarios = list(dict.fromkeys(subset["scenario"].tolist()))
        y_positions = np.arange(len(metrics))
        offsets = np.linspace(-0.27, 0.27, len(scenarios))
        colors = plt.cm.tab10(np.linspace(0, 1, len(scenarios)))
        for scenario, offset, color in zip(scenarios, offsets, colors):
            part = subset[subset["scenario"] == scenario].set_index("metric")
            for y, metric in zip(y_positions, metrics):
                if metric not in part.index:
                    continue
                row = part.loc[metric]
                ax.errorbar(
                    row["mean"], y + offset,
                    xerr=[[row["mean"] - row["ci_lower"]], [row["ci_upper"] - row["mean"]]],
                    fmt="o", capsize=3, color=color, label=scenario if y == 0 else None,
                )
        ax.set_yticks(y_positions, metrics)
        ax.invert_yaxis()
        ax.set_xlabel("Metric value (see metric name for unit)")
        ax.set_title("95% confidence intervals by scenario")
        ax.grid(axis="x", alpha=0.25)
        ax.legend(title="Scenario", fontsize=8)
        fig.tight_layout()
        path = WEEK6_FIGURES / f"scenario_ci_{file_stem}.png"
        fig.savefig(path, dpi=160, bbox_inches="tight")
        plt.close(fig)
        outputs.append(path)
    return outputs


def _html_table(intervals: pd.DataFrame) -> str:
    columns = ["scenario", "metric", "replications", "mean", "sample_standard_deviation", "confidence_level", "ci_lower", "ci_upper"]
    display = intervals[columns].copy()
    for col in ["mean", "sample_standard_deviation", "ci_lower", "ci_upper"]:
        display[col] = display[col].map(lambda value: f"{value:.4f}")
    display["confidence_level"] = display["confidence_level"].map(lambda value: f"{100 * value:.0f}%")
    header = "".join(f"<th>{html.escape(col.replace('_', ' ').title())}</th>" for col in columns)
    body = []
    for row in display.itertuples(index=False, name=None):
        cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in row)
        body.append(f"<tr>{cells}</tr>")
    return f"<table id='ci-table'><thead><tr>{header}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def _capacity_status_table(series: pd.DataFrame) -> str:
    """Show peak values and explain which percentages are supported by model state."""
    peak_class = int(series["classroom_location_count"].max())
    peak_lab = int(series["lab_computers_in_use"].max())
    peak_library = int(series["library_location_count"].max())
    peak_cafe_busy = int(series["cafeteria_in_service"].max())
    peak_cafe_people = int(series["cafeteria_location_count"].max())
    peak_class_ratio = peak_class / NOMINAL_CLASSROOM_SEATS * 100
    peak_lab_ratio = float((series["lab_computers_in_use"] / series["lab_model_capacity"]).max() * 100)
    peak_library_ratio = peak_library / LIBRARY_SEATS * 100
    peak_cafe_counter_ratio = peak_cafe_busy / 3 * 100
    rows = [
        ("Amphitheaters", "Not represented separately", "Not available", "Not available"),
        ("Classrooms", f"{peak_class} students in classroom state", "480 seats nominal", f"Peak demand/capacity ratio {peak_class_ratio:.1f}%; not room occupancy"),
        ("Computer laboratories", f"{peak_lab} computers in use", "Model admission threshold: 60 or 90", f"Peak use/threshold ratio {peak_lab_ratio:.1f}%; existing users are not removed when threshold changes"),
        ("Library", f"{peak_library} students in library state", "80 seats nominal", f"Peak demand/capacity ratio {peak_library_ratio:.1f}%; capacity is not enforced"),
        ("Cafeteria", f"{peak_cafe_people} students in cafeteria state; {peak_cafe_busy} counters busy", "3 counters", f"Peak counter use {peak_cafe_counter_ratio:.1f}%; room occupancy percentage is unavailable"),
    ]
    header = "<tr><th>Facility</th><th>Peak simulated state</th><th>Capacity reference</th><th>Interpretation</th></tr>"
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(value))}</td>" for value in row) + "</tr>" for row in rows)
    return f"<table><thead>{header}</thead><tbody>{body}</tbody></table>"


def _queue_summary_table(queue_summary: pd.DataFrame) -> str:
    columns = ["service", "arrivals", "rejected_arrivals", "mean_queue_length_time_average",
               "maximum_queue_length", "server_utilization"]
    display = queue_summary[columns].copy()
    display["mean_queue_length_time_average"] = display["mean_queue_length_time_average"].map(lambda value: f"{float(value):.3f}")
    display["server_utilization"] = display["server_utilization"].map(lambda value: f"{100 * float(value):.1f}%")
    headers = "".join(f"<th>{html.escape(column.replace('_', ' ').title())}</th>" for column in columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(value))}</td>" for value in row) + "</tr>"
        for row in display.itertuples(index=False, name=None)
    )
    return f"<table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table>"


def _queue_period_summary(queues: pd.DataFrame) -> pd.DataFrame:
    """Summarize minute-sampled queue lengths by the day's broad periods."""
    periods = [("morning", 0, 240), ("lunch peak", 240, 360), ("afternoon", 360, 630)]
    rows = []
    for label, start, end in periods:
        for service, group in queues.groupby("service"):
            mask = (group["time_min"] >= start) & (group["time_min"] < end)
            sample = group.loc[mask, "queue_length"]
            if sample.empty:
                raise ValueError(f"No {service} queue samples in period {label}")
            rows.append({
                "period": label,
                "service": service,
                "mean_queue_length_sampled": float(sample.mean()),
                "maximum_queue_length": int(sample.max()),
            })
    return pd.DataFrame(rows)


def _period_table(periods: pd.DataFrame) -> tuple[str, str]:
    options = "<option value='all'>All day</option>" + "".join(
        f"<option value='{html.escape(label)}'>{html.escape(label)}</option>"
        for label in periods["period"].drop_duplicates()
    )
    rows = []
    for row in periods.itertuples(index=False):
        rows.append(
            f"<tr data-period='{html.escape(str(row.period))}'>"
            f"<td>{html.escape(str(row.period))}</td>"
            f"<td>{html.escape(str(row.service))}</td>"
            f"<td>{row.mean_queue_length_sampled:.3f}</td>"
            f"<td>{int(row.maximum_queue_length)}</td></tr>"
        )
    table = (
        "<table id='queue-period-table'><thead><tr><th>Period</th><th>Service</th>"
        "<th>Mean sampled queue</th><th>Maximum queue</th></tr></thead><tbody>"
        + "".join(rows) + "</tbody></table>"
    )
    return options, table


def write_dashboard(intervals: pd.DataFrame, series: pd.DataFrame,
                    queue_summary: pd.DataFrame,
                    queue_periods: pd.DataFrame) -> Path:
    """Write a small self-contained HTML page with filters and generated figures."""
    scenario_options = "<option value='all'>All scenarios</option>" + "".join(
        f"<option value='{html.escape(str(name))}'>{html.escape(str(name))}</option>"
        for name in sorted(intervals["scenario"].unique())
    )
    metric_options = "<option value='all'>All metrics</option>" + "".join(
        f"<option value='{html.escape(str(name))}'>{html.escape(str(name))}</option>"
        for name in sorted(intervals["metric"].unique())
    )
    cafe_summary = queue_summary.set_index("service").loc["cafeteria"]
    print_summary = queue_summary.set_index("service").loc["printing"]
    avg_cafe_q = float(cafe_summary["mean_queue_length_time_average"])
    max_cafe_q = int(cafe_summary["maximum_queue_length"])
    avg_print_q = float(print_summary["mean_queue_length_time_average"])
    max_print_q = int(print_summary["maximum_queue_length"])
    ci_table = _html_table(intervals)
    capacity_table = _capacity_status_table(series)
    queue_table = _queue_summary_table(queue_summary)
    period_options, period_table = _period_table(queue_periods)
    image = lambda name: f"../../results/figures/week6/{name}"
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Faculty simulation dashboard — Week 6</title>
<style>
body{{font:16px/1.5 system-ui,Segoe UI,sans-serif;color:#18212b;max-width:1250px;margin:2rem auto;padding:0 1.2rem;background:#f7f9fb}}
h1,h2{{color:#153b5b}} .card{{background:white;border:1px solid #d9e1e8;border-radius:9px;padding:1rem 1.2rem;margin:1rem 0}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:1rem}} img{{max-width:100%;height:auto}} .note{{border-left:4px solid #c27b00;padding:.6rem 1rem;background:#fff8e8}}
label{{margin-right:1rem}} select{{padding:.4rem}} table{{border-collapse:collapse;width:100%;font-size:.9rem}} th,td{{text-align:left;border-bottom:1px solid #dde4ea;padding:.45rem}} th{{position:sticky;top:0;background:#eaf1f6}}
</style></head><body>
<h1>Faculty simulation dashboard</h1>
<p>Week 6 · outputs use the existing Week 4 simulator and Week 5 replications. Values are simulated, not campus measurements.</p>
<section class="card"><h2>Overview</h2><p>Service-only default queue simulations over 630 minutes: cafeteria queue time-average {avg_cafe_q:.2f}, maximum {max_cafe_q}; printer queue time-average {avg_print_q:.2f}, maximum {max_print_q}. The cafeteria trace uses its time-varying default arrival rate. The printer trace uses an independent 0.4 jobs/minute stream and capacity 10.</p></section>
<section class="card"><h2>Room and facility occupation</h2><img src="{image('room_occupation.png')}" alt="Location count and nominal capacity references"><div class="note">The Week 4 model does not assign students to individual rooms, enforce classroom or library capacities, or represent amphitheaters separately. Capacity lines are references; classroom and library ratios are demand-to-capacity comparisons, not validated room utilization rates.</div>{capacity_table}</section>
<section class="card"><h2>Queue lengths</h2><img src="{image('queue_evolution.png')}" alt="Cafeteria and printer queues over the simulated day"><div class="note">These are separate service-only simulations from the default arrival and service parameters, not queues coupled to the entrance/Markov movement model. Waiting-time statistics are omitted because the printer queue discipline is not specified. The Week 5 scenario printer metrics use the existing simulator's different job-generation rule and are shown as such.</div>{queue_table}<label>Simulation period <select id="period-filter">{period_options}</select></label>{period_table}<p>Scenario waiting-time and utilization intervals appear below.</p></section>
<section class="card"><h2>Scenario confidence intervals</h2><p>Student-t 95% intervals use independent Week 5 replications. An interval describes uncertainty in a scenario mean; overlapping intervals alone are not a formal significance test.</p><div class="note">The Week 5 scenario named one_lab_closed reduces aggregate capacity by one computer in code, not by one 30-computer lab. Printer scenario measures also inherit Week 4's student-step job-generation rule instead of the independent default stream.</div><label>Scenario <select id="scenario-filter">{scenario_options}</select></label><label>Metric <select id="metric-filter">{metric_options}</select></label>{ci_table}</section>
<section class="card"><h2>Scenario interval figures</h2><div class="grid"><img src="{image('scenario_ci_wait_times.png')}" alt="Waiting time intervals"><img src="{image('scenario_ci_resource_utilization.png')}" alt="Resource utilization intervals"><img src="{image('scenario_ci_end_of_day_and_losses.png')}" alt="Arrivals and loss intervals"><img src="{image('scenario_ci_cafeteria_queue.png')}" alt="Cafeteria queue intervals"></div></section>
<script>
const rows=[...document.querySelectorAll('#ci-table tbody tr')];
function filterRows(){{const s=document.getElementById('scenario-filter').value,m=document.getElementById('metric-filter').value;for(const r of rows){{r.hidden=(s!=='all'&&r.cells[0].textContent!==s)||(m!=='all'&&r.cells[1].textContent!==m)}}}}
document.getElementById('scenario-filter').addEventListener('change',filterRows);document.getElementById('metric-filter').addEventListener('change',filterRows);
const periodRows=[...document.querySelectorAll('#queue-period-table tbody tr')];document.getElementById('period-filter').addEventListener('change',e=>{{for(const r of periodRows){{r.hidden=e.target.value!=='all'&&r.dataset.period!==e.target.value}}}});
</script></body></html>"""
    path = WEEK6_DOCS / "dashboard.html"
    path.write_text(page, encoding="utf-8")
    return path


def generate_dashboard(collect: bool = True) -> Path:
    """Regenerate source telemetry, intervals, figures and the HTML dashboard."""
    ensure_week6_dirs()
    if collect:
        from src.week6.instrument import collect_base_day
        from src.week6.service_queues import collect_default_service_queues

        series = collect_base_day()
        queues, queue_summary = collect_default_service_queues()
    else:
        series = read_csv(
            TIME_SERIES_FILE,
            {"time_min", "classroom_location_count", "lab_computers_in_use", "library_location_count"},
        )
        queues = read_csv(
            WEEK6_DATA / "default_service_queue_time_series.csv",
            {"service", "time_min", "queue_length"},
        )
        queue_summary = read_csv(
            WEEK6_DATA / "default_service_queue_summary.csv",
            {"service", "mean_queue_length_time_average", "maximum_queue_length"},
        )
    scenarios = read_csv(SCENARIOS_FILE, {"scenario", "replication", "metric", "value"})
    validate_finite(scenarios, {"replication", "value"}, "Week 5 scenario metrics")
    intervals = confidence_intervals(scenarios)
    intervals_path = WEEK6_DATA / "scenario_confidence_intervals.csv"
    intervals.to_csv(intervals_path, index=False)
    queue_periods = _queue_period_summary(queues)
    queue_periods.to_csv(WEEK6_DATA / "queue_period_summary.csv", index=False)
    plot_room_occupation(series)
    plot_queues(queues)
    plot_metric_intervals(intervals)
    return write_dashboard(intervals, series, queue_summary, queue_periods)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reuse-time-series", action="store_true",
        help="Use the saved Week 6 base-day telemetry rather than rerun the instrumented model.",
    )
    args = parser.parse_args()
    output = generate_dashboard(collect=not args.reuse_time_series)
    print(f"Dashboard generated: {output}")


if __name__ == "__main__":
    main()
