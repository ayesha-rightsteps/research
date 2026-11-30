# figures_v5

Built with **SciencePlots** (base style `science` + `no-latex`) and **seaborn** (stripplot, pointplot, lineplot).
Same data, numbers and 95% t-intervals as v3 / v4 (the interval is given to seaborn as a function, no bootstrap).

- seaborn: `main_success`, `density`, `swarm_success`, `swarm_los`, `noise`, `timing`
- matplotlib under the SciencePlots style (v4 layout fixes kept): all other figures
- `framework.png`, `env_scene.png`: copied from `figures_v4` (unchanged)

Script: `build/make_figures_v5.py` (imports `make_figures_v4.py`). Needs matplotlib, scipy, torch, gymnasium,
seaborn, SciencePlots, pandas. Run from the repository root.
