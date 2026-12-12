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
