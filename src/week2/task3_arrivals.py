
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# TASK 3: PIECEWISE ARRIVAL RATE
# Faculty Simulation Project - Week 2
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = PROJECT_ROOT / "results" / "week2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Time is measured in minutes from 07:30
# Each period has a constant arrival rate.

periods = [
    {"start": 0,   "end": 30,  "rate": 15, "label": "07:30-08:00"},
    {"start": 30,  "end": 120, "rate": 3,  "label": "08:00-09:30"},
    {"start": 120, "end": 230, "rate": 4,  "label": "09:30-11:20"},
    {"start": 230, "end": 330, "rate": 3,  "label": "11:20-13:00"},
    {"start": 330, "end": 430, "rate": 5,  "label": "13:00-14:40"},
    {"start": 430, "end": 630, "rate": 1,  "label": "14:40-18:00"}
]

# --------------------------------------------------
# 1. Calculate expected arrivals in each period
# --------------------------------------------------

print("\n========== EXPECTED ARRIVALS ==========")

total_expected = 0

results = []

for period in periods:

    duration = period["end"] - period["start"]
    rate = period["rate"]

    expected = rate * duration

    total_expected += expected

    results.append({
        "Period": period["label"],
        "Duration_minutes": duration,
        "Arrival_rate": rate,
        "Expected_arrivals": expected
    })

    print(
        f"{period['label']}: "
        f"{rate} x {duration} = {expected:.0f} students"
    )

print(f"\nTotal expected daily arrivals: {total_expected:.0f}")

# --------------------------------------------------
# 2. Calculate arrivals between 07:30 and 09:30
# --------------------------------------------------

expected_morning = (
    15 * 30 +
    3 * 90
)

print("\n========== MORNING ARRIVALS ==========")
print(f"Expected arrivals: {expected_morning} students")

# --------------------------------------------------
# 3. Save the results
# --------------------------------------------------

df = pd.DataFrame(results)

df.to_csv(
    RESULTS_DIR / "task3_arrival_rates.csv",
    index=False
)

# --------------------------------------------------
# 4. Define and plot lambda(t)
# --------------------------------------------------

plt.figure(figsize=(12, 6))

for period in periods:

    plt.hlines(
        y=period["rate"],
        xmin=period["start"],
        xmax=period["end"],
        linewidth=3
    )

    plt.vlines(
        x=period["end"],
        ymin=0,
        ymax=period["rate"],
        linestyles="dashed",
        alpha=0.5
    )

# Vertical time labels
time_labels = [
    "07:30", "08:00", "09:30",
    "11:20", "13:00", "14:40", "18:00"
]

time_positions = [0, 30, 120, 230, 330, 430, 630]

plt.xticks(time_positions, time_labels)

plt.xlabel("Time of day")
plt.ylabel("Arrival rate (students/minute)")
plt.title("Piecewise-Constant Arrival Rate λ(t)")

plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "task3_arrival_rate.png",
    dpi=300
)

plt.show()

print("\nTask 3 completed successfully!")
