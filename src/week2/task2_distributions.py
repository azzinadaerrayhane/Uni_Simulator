
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from scipy import stats

# --------------------------------------------------
# TASK 2: DISTRIBUTION FITTING AND GOODNESS-OF-FIT
# Faculty Simulation Project - Week 2
# --------------------------------------------------

# 1. Reproducibility
np.random.seed(42)

# 2. Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed" / "week2"
RESULTS_DIR = PROJECT_ROOT / "results" / "week2"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 3. Significance level
ALPHA = 0.05

# Number of bootstrap simulations for the K-S test
BOOTSTRAP_REPETITIONS = 999

# 4. Load generated datasets
arrival_df = pd.read_csv(
    DATA_DIR / "entrance_interarrival_times.csv"
)

service_df = pd.read_csv(
    DATA_DIR / "cafeteria_service_times.csv"
)

# 5. Organize the seven datasets
datasets = {}

for period in arrival_df["period"].unique():

    values = arrival_df[
        arrival_df["period"] == period
    ]["interarrival_time"].to_numpy()

    datasets[f"Entrance {period}"] = values

datasets["Cafeteria service"] = (
    service_df["service_time"].to_numpy()
)


# --------------------------------------------------
# FUNCTION: GOODNESS-OF-FIT TESTS
# --------------------------------------------------

def analyze_exponential(data, dataset_name):

    n = len(data)

    # Estimate exponential scale and rate
    sample_mean = np.mean(data)
    estimated_scale = sample_mean
    estimated_rate = 1 / estimated_scale

    # --------------------------------------------------
    # CHI-SQUARE GOODNESS-OF-FIT TEST
    # --------------------------------------------------

    # Create 10 equiprobable intervals
    probabilities = np.linspace(0, 1, 11)

    bin_edges = stats.expon.ppf(
        probabilities,
        scale=estimated_scale
    )

    bin_edges[0] = 0
    bin_edges[-1] = np.inf

    # Observed frequencies
    observed, _ = np.histogram(
        data,
        bins=bin_edges
    )

    # Expected frequencies
    expected = np.full(10, n / 10)

    # Chi-square statistic
    chi_statistic = np.sum(
        (observed - expected) ** 2 / expected
    )

    # Degrees of freedom:
    # Number of bins - 1 - estimated parameters
    degrees_freedom = 10 - 1 - 1

    chi_pvalue = stats.chi2.sf(
        chi_statistic,
        degrees_freedom
    )

    # --------------------------------------------------
    # KOLMOGOROV-SMIRNOV TEST
    # PARAMETRIC BOOTSTRAP
    # --------------------------------------------------

    # Calculate the observed K-S statistic
    ks_statistic = stats.kstest(
        data,
        "expon",
        args=(0, estimated_scale)
    ).statistic

    bootstrap_statistics = []

    for _ in range(BOOTSTRAP_REPETITIONS):

        # Generate a sample from the fitted distribution
        simulated = np.random.exponential(
            scale=estimated_scale,
            size=n
        )

        # Re-estimate the parameter for this sample
        simulated_scale = np.mean(simulated)

        # Calculate K-S statistic after fitting
        simulated_ks = stats.kstest(
            simulated,
            "expon",
            args=(0, simulated_scale)
        ).statistic

        bootstrap_statistics.append(simulated_ks)

    bootstrap_statistics = np.array(
        bootstrap_statistics
    )

    # Bootstrap p-value
    ks_pvalue = (
        1 + np.sum(
            bootstrap_statistics >= ks_statistic
        )
    ) / (BOOTSTRAP_REPETITIONS + 1)

    # --------------------------------------------------
    # RESULTS
    # --------------------------------------------------

    chi_decision = (
        "Do not reject H0"
        if chi_pvalue > ALPHA
        else "Reject H0"
    )

    ks_decision = (
        "Do not reject H0"
        if ks_pvalue > ALPHA
        else "Reject H0"
    )

    print(f"\n========== {dataset_name} ==========")

    print(f"Number of observations: {n}")
    print(f"Sample mean: {sample_mean:.4f}")
    print(f"Estimated rate: {estimated_rate:.4f}")

    print("\nChi-square test:")
    print(f"Statistic: {chi_statistic:.4f}")
    print(f"Degrees of freedom: {degrees_freedom}")
    print(f"P-value: {chi_pvalue:.4f}")
    print(f"Decision: {chi_decision}")

    print("\nKolmogorov-Smirnov test:")
    print(f"Statistic: {ks_statistic:.4f}")
    print(f"Bootstrap p-value: {ks_pvalue:.4f}")
    print(f"Decision: {ks_decision}")

    return {
        "Dataset": dataset_name,
        "Observations": n,
        "Distribution": "Exponential",
        "Estimated_rate": estimated_rate,
        "Estimated_mean": estimated_scale,
        "Chi_square_statistic": chi_statistic,
        "Chi_square_df": degrees_freedom,
        "Chi_square_pvalue": chi_pvalue,
        "Chi_square_decision": chi_decision,
        "KS_statistic": ks_statistic,
        "KS_bootstrap_pvalue": ks_pvalue,
        "KS_decision": ks_decision
    }


# --------------------------------------------------
# 6. ANALYZE ALL DATASETS
# --------------------------------------------------

results = []

for name, values in datasets.items():

    result = analyze_exponential(values, name)

    results.append(result)


# --------------------------------------------------
# 7. SAVE RESULTS IN A CSV FILE
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df.to_csv(
    RESULTS_DIR / "task2_goodness_of_fit.csv",
    index=False
)

print("\n========== FINAL SUMMARY ==========")

print(
    results_df[
        [
            "Dataset",
            "Estimated_rate",
            "Chi_square_pvalue",
            "Chi_square_decision",
            "KS_bootstrap_pvalue",
            "KS_decision"
        ]
    ].to_string(index=False)
)


# --------------------------------------------------
# 8. PLOT HISTOGRAMS WITH FITTED DISTRIBUTIONS
# --------------------------------------------------

fig, axes = plt.subplots(4, 2, figsize=(14, 15))

for ax, (name, values) in zip(axes.flat, datasets.items()):

    estimated_scale = np.mean(values)

    ax.hist(
        values,
        bins=25,
        density=True,
        alpha=0.7,
        edgecolor="black",
        label="Generated data"
    )

    x = np.linspace(
        0,
        np.max(values),
        300
    )

    fitted_density = stats.expon.pdf(
        x,
        scale=estimated_scale
    )

    ax.plot(
        x,
        fitted_density,
        linewidth=2,
        label="Fitted exponential"
    )

    ax.set_title(name)
    ax.set_xlabel("Time (minutes)")
    ax.set_ylabel("Density")
    ax.legend()

# Remove the unused eighth subplot
fig.delaxes(axes.flat[7])

plt.suptitle(
    "Week 2 - Exponential Distribution Fitting",
    fontsize=15
)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "task2_distribution_fitting.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nTask 2 completed successfully!")
