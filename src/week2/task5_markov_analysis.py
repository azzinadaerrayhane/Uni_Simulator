
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# --------------------------------------------------
# TASK 5: MARKOV CHAIN ANALYSIS
# Faculty Simulation Project - Week 2
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RESULTS_DIR = PROJECT_ROOT / "results" / "week2"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# 1. Define the states

states = [
    "Classroom",
    "Lab",
    "Library",
    "Cafeteria",
    "Outdoor"
]

# 2. Transition matrix from the professor's PDF

P = np.array([
    [0.60, 0.10, 0.10, 0.10, 0.10],
    [0.20, 0.50, 0.10, 0.10, 0.10],
    [0.30, 0.10, 0.40, 0.10, 0.10],
    [0.40, 0.10, 0.10, 0.30, 0.10],
    [0.40, 0.10, 0.15, 0.15, 0.20]
])

# 3. Initial distribution: all students outdoors

pi_0 = np.array([0, 0, 0, 0, 1])

# --------------------------------------------------
# 4. CHECK IRREDUCIBILITY
# --------------------------------------------------

# A Markov chain is irreducible if every state
# can reach every other state.

irreducible = True

for i in range(len(states)):

    for j in range(len(states)):

        if not np.any(
            np.linalg.matrix_power(P, k)[i, j] > 0
            for k in range(1, 6)
        ):
            irreducible = False

print("\n========== IRREDUCIBILITY ==========")

print("Irreducible:", irreducible)

# --------------------------------------------------
# 5. CHECK APERIODICITY
# --------------------------------------------------

# A positive self-transition probability
# means the state has period 1.

self_transitions = np.diag(P)

aperiodic = np.all(self_transitions > 0)

print("\n========== APERIODICITY ==========")

for i, state in enumerate(states):

    print(
        f"{state}: P({state},{state}) = "
        f"{self_transitions[i]:.2f}"
    )

print("Aperiodic:", aperiodic)

# --------------------------------------------------
# 6. CALCULATE pi(t), t = 1,...,8
# --------------------------------------------------

print("\n========== DISTRIBUTION OVER TIME ==========")

distributions = []

for t in range(1, 9):

    # Calculate P raised to power t
    P_t = np.linalg.matrix_power(P, t)

    # Calculate pi(t)
    pi_t = pi_0 @ P_t

    distributions.append(pi_t)

    print(f"\nt = {t}")

    for i, state in enumerate(states):

        print(f"{state}: {pi_t[i]:.6f}")

# Save distributions
time_df = pd.DataFrame(
    distributions,
    columns=states,
    index=range(1, 9)
)

time_df.index.name = "Time_step"

time_df.to_csv(
    RESULTS_DIR / "task5_distributions_over_time.csv"
)

# --------------------------------------------------
# 7. CALCULATE STATIONARY DISTRIBUTION
# --------------------------------------------------

# Stationary distribution satisfies:
# pi * P = pi
# and sum(pi) = 1.

# Equivalent system:
# (P.T - I) * pi.T = 0

A = P.T - np.eye(len(states))

# Replace one dependent equation with sum(pi) = 1
A[-1, :] = 1

b = np.zeros(len(states))
b[-1] = 1

stationary = np.linalg.solve(A, b)

print("\n========== STATIONARY DISTRIBUTION ==========")

for i, state in enumerate(states):

    print(f"{state}: {stationary[i]:.6f}")

print(f"Sum of probabilities: {stationary.sum():.6f}")

# Verify pi * P = pi
verification = stationary @ P

print(
    "Stationary verification:",
    np.allclose(verification, stationary)
)

# --------------------------------------------------
# 8. EXPECTED NUMBER OF STUDENTS IN THE LIBRARY
# --------------------------------------------------

number_of_students = 900

library_index = states.index("Library")

library_probability = stationary[library_index]

expected_library_students = (
    number_of_students * library_probability
)

print("\n========== LIBRARY ESTIMATION ==========")

print(
    f"Library stationary probability: "
    f"{library_probability:.6f}"
)

print(
    f"Expected students in library: "
    f"{expected_library_students:.2f}"
)

# Save stationary distribution
stationary_df = pd.DataFrame({
    "Location": states,
    "Stationary_probability": stationary,
    "Expected_students_out_of_900": (
        stationary * number_of_students
    )
})

stationary_df.to_csv(
    RESULTS_DIR / "task5_stationary_distribution.csv",
    index=False
)

# --------------------------------------------------
# 9. PLOT DISTRIBUTION EVOLUTION
# --------------------------------------------------

plt.figure(figsize=(11, 6))

for i, state in enumerate(states):

    plt.plot(
        range(1, 9),
        time_df[state],
        marker="o",
        linewidth=2,
        label=state
    )

plt.xlabel("Time step (30-minute intervals)")
plt.ylabel("Probability")
plt.title("Evolution of Student Location Probabilities")

plt.xticks(range(1, 9))
plt.ylim(0, 1)
plt.grid(True, alpha=0.3)
plt.legend()

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "task5_probability_evolution.png",
    dpi=300
)

plt.show()

# --------------------------------------------------
# 10. PLOT STATIONARY DISTRIBUTION
# --------------------------------------------------

plt.figure(figsize=(9, 5))

plt.bar(
    states,
    stationary
)

plt.xlabel("Location")
plt.ylabel("Stationary probability")
plt.title("Stationary Distribution of Student Locations")

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "task5_stationary_distribution.png",
    dpi=300
)

plt.show()

print("\nTask 5 completed successfully!")
