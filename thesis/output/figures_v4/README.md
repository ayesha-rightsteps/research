# figures_v4

Same data, same numbers, same style as `figures_v3` (Ayesha's folders `figures_v2` and `figures_v3` are untouched).
Only layout fixes. Scripts: `build/make_figures_v4.py`, `build/make_env_figure_v4.py`, `build/make_diagrams_v4.py`.

| Figure | Fix |
|---|---|
| `alpha_by_tau` | Legend was drawn over the hand-coded rule line in panel (a); moved below the panels. |
| `main_forest` | Added the key for filled / open / diamond markers (they were unexplained). |
| `rank_vs_paper` | Long method names overlapped panel (a); names wrapped, panels spaced. |
| `lead_all_settings` | Rows grouped by kind of test (discs, targets, drones, noise) with separators; label spacing fixed. |
| `static_targets`, `assign_every_50` | Column of differences labelled "Change" and spaced away from panel (b). |
| `env_scene` | "sensor range 100" label was cut at the panel edge; now inside the panel. |

Rebuild (needs matplotlib, scipy, torch, gymnasium): run the three scripts from the repository root.
