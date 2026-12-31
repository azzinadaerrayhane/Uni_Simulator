# Faculty Simulation Project

Week 1 starter structure for the Modeling and Simulation project.

## Setup
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Data
- `data/raw/faculty_default_data.csv`: default parameter values transcribed from the project sheet. These are NOT measured observations.
- `data/raw/measurement_template.csv`: blank template for real campus measurements.

## Diagrams
See `diagrams/week1_diagrams.md`. Copy the Mermaid code blocks into https://mermaid.live.

Keep measured observations separate from default/assumed values and document the source of every value in the report.

## Week 6
The Week 6 dashboard and comparison preparation reuse saved Week 5 replication outputs and the Week 4 simulator. Install the project requirements first, then run from the repository root:

```powershell
python -m src.week6.run_week6
```

Open `docs/week6/dashboard.html` in a browser. Generated time-series data and confidence intervals are saved under `data/processed/week6/`; figures are saved under `results/figures/week6/`. The report source is `docs/week6/week6.tex`, the presentation plan is `docs/week6/presentation_outline.md`, and the JMT model specification and execution status are in `docs/week6/second_tool_comparison.md`.

The dashboard labels unsupported room-level outputs. The Week 4 simulator does not assign amphitheater occupancy or enforce classroom/library capacities. The Week 5 scenario called `one_lab_closed` currently changes capacity by one computer, so it must not be interpreted as a full lab closure. JMT and a LaTeX compiler are not part of the current environment; the JMT specification is not an executed external-tool result.
