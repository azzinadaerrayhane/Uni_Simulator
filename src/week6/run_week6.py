"""Run the reproducible Week 6 data, dashboard and comparison preparation."""

from __future__ import annotations

import argparse

from src.week6.comparison import prepare_comparison
from src.week6.dashboard import generate_dashboard


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reuse-time-series",
        action="store_true",
        help="Reuse data/processed/week6/base_day_time_series.csv.",
    )
    args = parser.parse_args()
    prepare_comparison()
    dashboard = generate_dashboard(collect=not args.reuse_time_series)
    print(f"Week 6 dashboard: {dashboard}")
    print("JMT is not run by this command; see docs/week6/second_tool_comparison.md.")


if __name__ == "__main__":
    main()
