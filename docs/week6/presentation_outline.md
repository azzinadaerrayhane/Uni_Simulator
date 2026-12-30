# Week 6 presentation outline (15 minutes)

## Speakers and timing

| Time | Speaker | Section | Main points |
|---|---|---|---|
| 0:00–3:00 | Ketfi Rayene | Motivation and system | Faculty questions, one-day scope, entities/resources, data sources, and what is measured versus simulated. |
| 3:00–6:00 | Azzi Nada Errayhane | Stochastic and analytical models | Piecewise entrance rates, 30-minute Markov chain, cafeteria/printer queue references, and Petri-net lab model. |
| 6:00–9:30 | Abaoui Rihab | Simulator and validation | Week 4 architecture, LCG, CO₂ model, conservation check, and Week 5 queue validation results. |
| 9:30–12:30 | Azzi Nada Errayhane | Experiments and dashboard demo | Scenario confidence intervals, sensitivity results, location and queue views, and dashboard limitations. |
| 12:30–15:00 | Ketfi Rayene | Second tool and conclusions | JMT specification/status, recommendations, model limitations, and next steps. |

## Live demonstration plan

1. From the repository root, run `python -m src.week6.run_week6` to regenerate Week 6 figures and the dashboard from saved Week 5 replication data and fixed-seed simulations.
2. Open `docs/week6/dashboard.html` in a browser.
3. Show the location-count plots and explain why amphitheater occupancy is unavailable and why nominal classroom/library ratios are not validated occupancy percentages.
4. Show the default service-only cafeteria and independent printer queue traces. Explain that these are separate from the integrated Markov movement model.
5. Filter the confidence interval table by scenario and metric, then filter queue summaries by time period. Explain that the intervals estimate scenario means and are not, by themselves, significance tests.
6. Open `docs/week6/second_tool_comparison.md` to show the JMT model specification. State clearly that JMT was not installed or run, so there are no external-tool results to demonstrate.

## Presentation materials

- Dashboard: `docs/week6/dashboard.html`
- Dashboard figures: `results/figures/week6/`
- Final report source: `docs/week6/week6.tex`
- Second-tool model specification and status: `docs/week6/second_tool_comparison.md`

Use the generated figures and existing Week 2–5 results. Do not present synthetic data as campus measurements or describe the Week 5 `one_lab_closed` output as a true 30-computer lab closure.
