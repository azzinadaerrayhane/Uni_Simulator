
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx

from pathlib import Path

# --------------------------------------------------
# TASK 4: MARKOV CHAIN AND TRANSITION MATRIX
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

# 2. Define the transition matrix from the professor's PDF

P = np.array([
    [0.60, 0.10, 0.10, 0.10, 0.10],
    [0.20, 0.50, 0.10, 0.10, 0.10],
    [0.30, 0.10, 0.40, 0.10, 0.10],
    [0.40, 0.10, 0.10, 0.30, 0.10],
    [0.40, 0.10, 0.15, 0.15, 0.20]
])

# 3. Display the transition matrix

print("\n========== TRANSITION MATRIX ==========")

transition_df = pd.DataFrame(
    P,
    index=states,
    columns=states
)

print(transition_df)

# 4. Check that each row sums to 1

print("\n========== ROW SUM CHECK ==========")

for i, state in enumerate(states):

    row_sum = np.sum(P[i])

    print(f"{state}: {row_sum:.2f}")

    if not np.isclose(row_sum, 1):
        raise ValueError(
            f"Invalid transition probabilities for {state}"
        )

print("\nAll rows sum to 1. The matrix is valid.")

# Save transition matrix
transition_df.to_csv(
    RESULTS_DIR / "task4_transition_matrix.csv"
)

# 5. Build the transition graph

G = nx.DiGraph()

# Add all states
G.add_nodes_from(states)

# Add transitions and their probabilities
for i, source in enumerate(states):

    for j, destination in enumerate(states):

        probability = P[i, j]

        if probability > 0:

            G.add_edge(
                source,
                destination,
                weight=probability
            )

# Circular node arrangement
positions = nx.circular_layout(G)

plt.figure(figsize=(12, 10))

# Draw nodes
nx.draw_networkx_nodes(
    G,
    positions,
    node_size=3500
)

# Draw node labels
nx.draw_networkx_labels(
    G,
    positions,
    font_size=9,
    font_weight="bold"
)

# Draw directed edges, including curved reverse edges
nx.draw_networkx_edges(
    G,
    positions,
    arrows=True,
    arrowsize=15,
    width=1.3,
    connectionstyle="arc3,rad=0.12",
    min_source_margin=22,
    min_target_margin=22
)

# Display transition probabilities
edge_labels = {
    (u, v): f"{data['weight']:.2f}"
    for u, v, data in G.edges(data=True)
}

nx.draw_networkx_edge_labels(
    G,
    positions,
    edge_labels=edge_labels,
    font_size=7,
    label_pos=0.5,
    rotate=False
)

plt.title(
    "Markov Chain - Student Movement Between Locations",
    fontsize=14
)

plt.axis("off")
plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "task4_transition_graph.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nTask 4 completed successfully!")
