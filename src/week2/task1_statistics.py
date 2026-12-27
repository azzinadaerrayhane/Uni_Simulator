
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# --------------------------------------------------
# TASK 1: STATISTICS AND HISTOGRAMS
# Faculty Simulation Project - Week 2
# --------------------------------------------------

# 1. Reproducibility: use a fixed random seed
np.random.seed(42)

# 2. Define the project folders
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed" / "week2"
RESULTS_DIR = PROJECT_ROOT / "results" / "week2"

DATA_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 3. Default arrival rates from the professor's PDF
# Duration is expressed in minutes.
arrival_periods = [
    {"period": "07:30-08:00", "duration": 30, "rate": 15},
    {"period": "08:00-09:30", "duration": 90, "rate": 3},
    {"period": "09:30-11:20", "duration": 110, "rate": 4},
    {"period": "11:20-13:00", "duration": 100, "rate": 3},
    {"period": "13:00-14:40", "duration": 100, "rate": 5},
    {"period": "14:40-18:00", "duration": 200, "rate": 1}
]

# 4. Generate synthetic interarrival times
# Each period has its own constant Poisson arrival rate.

arrival_records = []

for period in arrival_periods:

    duration = period["duration"]
    rate = period["rate"]
    elapsed_time = 0

    while True:

        # Exponential interarrival time
        interarrival = np.random.exponential(scale=1 / rate)

        elapsed_time += interarrival

        # Stop when the next arrival is outside this period
        if elapsed_time > duration:
            break

        arrival_records.append({
            "period": period["period"],
            "arrival_rate": rate,
            "interarrival_time": interarrival
        })

# Convert the generated observations into a DataFrame
arrival_df = pd.DataFrame(arrival_records)

# Save the generated entrance data
arrival_df.to_csv(
    DATA_DIR / "entrance_interarrival_times.csv",
    index=False
)

# 5. Generate synthetic cafeteria service times
# Professor's default: exponential distribution, mean = 1.2 min

service_mean = 1.2
number_of_services = 1000

service_times = np.random.exponential(
    scale=service_mean,
    size=number_of_services
)

service_df = pd.DataFrame({
    "service_time": service_times
})

# Save the generated cafeteria data
service_df.to_csv(
    DATA_DIR / "cafeteria_service_times.csv",
    index=False
)

# 6. Calculate descriptive statistics

print("\n========== ENTRANCE INTERARRIVAL TIMES ==========")

arrival_summary = arrival_df.groupby("period")[
    "interarrival_time"
].agg(["count", "mean", "var"])

print(arrival_summary)

print("\n========== CAFETERIA SERVICE TIMES ==========")

service_mean_sample = np.mean(service_times)
service_variance_sample = np.var(service_times, ddof=1)

print(f"Number of observations: {number_of_services}")
print(f"Sample mean: {service_mean_sample:.4f} minutes")
print(f"Sample variance: {service_variance_sample:.4f} minutes^2")

# 7. Save statistical summaries

arrival_summary.to_csv(
    RESULTS_DIR / "entrance_statistics.csv"
)

service_summary = pd.DataFrame({
    "Statistic": ["Mean", "Variance"],
    "Value": [service_mean_sample, service_variance_sample]
})

service_summary.to_csv(
    RESULTS_DIR / "cafeteria_statistics.csv",
    index=False
)

# 8. Create histograms

fig, axes = plt.subplots(2, 4, figsize=(16, 9))

# Six entrance histograms, one per time period
for i, period in enumerate(arrival_periods):

    ax = axes.flat[i]

    period_data = arrival_df[
        arrival_df["period"] == period["period"]
    ]["interarrival_time"]

    ax.hist(period_data, bins=25, edgecolor="black")

    ax.set_title(period["period"])
    ax.set_xlabel("Interarrival time (minutes)")
    ax.set_ylabel("Frequency")

# Cafeteria service-time histogram
axes.flat[6].hist(
    service_times,
    bins=30,
    edgecolor="black"
)

axes.flat[6].set_title("Cafeteria Service Times")
axes.flat[6].set_xlabel("Service time (minutes)")
axes.flat[6].set_ylabel("Frequency")

# Remove the unused eighth plot
fig.delaxes(axes.flat[7])

plt.suptitle(
    "Week 2 - Histograms of Interarrival and Service Times",
    fontsize=14
)

plt.tight_layout()

# Save the figure
plt.savefig(
    RESULTS_DIR / "task1_histograms.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nTask 1 completed successfully!")
print(f"Generated data saved in: {DATA_DIR}")
print(f"Results saved in: {RESULTS_DIR}")
