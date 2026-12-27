"""Task 1: justify terminating vs. steady-state analysis."""
from pathlib import Path
from src.week5.common import PROJECT_ROOT

def main():
    output_dir = PROJECT_ROOT / "results" / "week5"
    output_dir.mkdir(parents=True, exist_ok=True)

    report = """Week 5 – Task 1: Simulation type

1. One-day faculty model: TERMINATING simulation.
   The model has a meaningful beginning (the start of the working day) and a meaningful
   ending (the end of the working day). Measures such as total daily arrivals, daily
   number of people present, room utilization over the day, and daily waiting-time
   summaries should therefore be analyzed using independent replications of one day.
   The initial conditions must be specified consistently for every replication.

2. Cafeteria noon peak: a STEADY-STATE approximation may be studied separately.
   The noon cafeteria queue can be analyzed over a sustained busy-period window if the
   objective is to estimate long-run queue behavior under approximately constant peak
   conditions. This requires a warm-up period, a stable operating regime, and a clearly
   defined observation interval. The full time-varying faculty day should not be treated
   as steady state.

Conclusion:
Use terminating analysis for the full faculty day. Use a separate steady-state-style
cafeteria experiment only when its constant-rate assumptions and observation window
are explicitly justified.
"""
    path = output_dir / "task1_simulation_type.txt"
    path.write_text(report, encoding="utf-8")
    print(f"Saved: {path}")

if __name__ == "__main__":
    main()
