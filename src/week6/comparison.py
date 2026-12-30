"""Prepare a second-tool model specification and summarize available validation."""

from __future__ import annotations

import pandas as pd

from src.week6.common import (
    WEEK6_DATA,
    WEEK6_DOCS,
    ensure_week6_dirs,
    read_csv,
    validate_finite,
)


VALIDATION_FILE = (
    WEEK6_DATA.parents[2]
    / "results"
    / "figures"
    / "week5"
    / "task4_analytical_validation.csv"
)


SPEC = """# Second-tool model specification and comparison status

## Selected subsystem

Use the cafeteria at the noon peak as an M/M/3 queue. The Week 3 analytical model
and Week 5 Python validation use this same subsystem and parameter set. A JMT model
was not executed in this environment: JMT is not installed. This file is a setup
specification, not evidence of an external-tool run or output.

## JMT setup to perform

| Setting | Value | Source / status |
|---|---:|---|
| Customer class | Cafeteria student | Project model |
| Arrival process | Poisson | M/M/3 analytical and Week 5 validation assumptions |
| Arrival rate | 2 students/minute | `data/raw/faculty_default_data.csv`, cafeteria peak row |
| Service stations | 3 parallel counters | Default CSV and Week 3 model |
| Service time | Exponential, mean 1.2 minutes | Default CSV |
| Queue | One waiting line, FIFO | FIFO is stated in `docs/week3/week3.tex` for its M/M/c model |
| Queue capacity | Unlimited | Week 3 M/M/c model |
| Routing | One open arrival stream to the counter pool, then departure | Queue-model specification |

Build one open-class model in JMT with an external Poisson source, a three-server
exponential service center, and a sink. Use time units of minutes. For a fair
comparison, run the same arrival/service assumptions used by the Week 5 Python
validation. Record mean waiting time, mean system time, throughput, mean queue
length, and counter utilization, plus run length, warm-up, and confidence settings.
Those external run settings must be recorded when JMT is actually run; they are not
invented here.

## Existing Python results

`results/figures/week5/task4_analytical_validation.csv` contains the actual Week 5
Python validation means and intervals beside Week 3 analytical values. The values
are reproduced in `data/processed/week6/python_validation_vs_analytical.csv`.
They are a Python-versus-analytical comparison, not a JMT comparison.

## Interpretation and limitations

The Week 5 validator uses an exponential interarrival process at 2 students/minute,
exponential service with mean 1.2 minutes, and three counters. This is a deliberately
steady-state queue experiment, not the full time-varying faculty-day simulator.
Agreement with the Week 3 analytical values checks the Python queue implementation.
It does not validate the movement model or establish agreement with JMT.

JMT is useful for building a queue visually and obtaining queueing measures without
writing a discrete-event engine. The Python model is reproducible within the shared
repository and easier to connect to the faculty simulator. JMT requires a separate
model file and run configuration, and no comparison of execution effort or output
can be reported until the model is built and run there.

## Remaining external-tool action

Install/open JMT, construct the model above, record its version and run settings,
export the result table, and add the actual JMT results before claiming an external
comparison. Do not fill this section with analytical or Python values as though they
came from JMT.
"""


def prepare_comparison() -> pd.DataFrame:
    """Copy verified Week 5 validation values into a Week 6 comparison table."""
    ensure_week6_dirs()
    data = read_csv(
        VALIDATION_FILE,
        {
            "metric", "simulation_mean", "ci95_lower", "ci95_upper",
            "analytical_value", "analytical_value_inside_ci95",
        },
    )
    validate_finite(
        data,
        {"simulation_mean", "ci95_lower", "ci95_upper", "analytical_value"},
        "Week 5 analytical validation",
    )
    data["data_kind"] = "WEEK5_PYTHON_SIMULATION_VS_WEEK3_ANALYTICAL_REFERENCE"
    data["campus_measurement"] = False
    output = WEEK6_DATA / "python_validation_vs_analytical.csv"
    data.to_csv(output, index=False)
    (WEEK6_DOCS / "second_tool_comparison.md").write_text(SPEC, encoding="utf-8")
    return data


if __name__ == "__main__":
    result = prepare_comparison()
    print(f"Prepared {len(result)} Python-versus-analytical rows.")
    print("JMT remains unexecuted; see docs/week6/second_tool_comparison.md.")
