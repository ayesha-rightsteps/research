# Thesis fact sheet — single source of truth for writing

Built 2026-11-30 by reading the code, the run configs, the result files and the papers (not from memory).
**Rule while writing:** every number, setting and claim in the thesis must come from this file or from the
source file named next to it. If something is not here, check the source before writing it.

Paths are relative to `ayesha/sandbox/` unless they start with `bin/` or `thesis/`.

---

## 1. Identity (from the approved synopsis)

| Item | Value |
|---|---|
| Title (approved) | Multi-Agent Proximal Policy Optimization for Joint Dynamic Target Assignment and Collision Avoidance in UAV Systems |
| Student | Ayesha Khalil, CIIT/SP25-RCS-009/ATD |
| Program | MS (CS), specialisation Artificial Intelligence |
| Department / campus | Computer Science, COMSATS University Islamabad, Abbottabad Campus |
| Faculty | Faculty of Information Science and Technology (as in the senior thesis — confirm) |
| Supervisor | Dr. Faisal Rehman, Associate Professor |
| Co-supervisor | Mr. Ehzaz Mustafa, Lecturer |
| Members | Dr. Sardar Khaliq uz Zaman, Assistant Professor; Dr. Nuhman ul Haq, Assistant Professor |
| Admission / synopsis | 28-02-2025 / 18-06-2026 |
| Unknown yet | Submission semester, external examiner, Head of Department |

Synopsis objectives (verbatim meaning):
1. Design and implement PAH (inputs τ, d_target, n_conflict → α) inside a unified observation with Hungarian assignment and conflict graph, 2D.
2. Test on different numbers of drones.
3. Ablations isolating conflict graph, Hungarian assignment and PAH, with learned α vs fixed-coefficient baseline.

---

## 2. Final method (v4) — exactly as implemented

Sources: `code/notebooks/v4/common/env_v4.py`, `v3_env.py` (ConflictGraph, Actor, PAHNormalizer),
`mappo_v4.py`, `02-redesign/train.py`, run `config.json` files. **All 186 final configs checked: identical
shared settings** (script run 2026-11-30).

### 2.1 Environment
| Quantity | Value | Note |
|---|---|---|
| World | 500 × 500 units (1 unit = 1 m), 2D | positions clipped to the square |
| Drones | Stage 2: 5 · Stage 3: 8 | holonomic point masses, no heading |
| Obstacles | Static discs, radius 12. Stage 2: 10 · Stage 3: 20 | placed by rejection sampling: no overlap (centres ≥ 26 apart), ≥ 20 from every drone start and target |
| Start positions | Uniform in [10, 490]², drones and targets ≥ 6 apart | |
| Targets | One per drone, move at speed 1 unit/step in a random direction; bounce off walls (10 from edge) and off discs (at 12 + 3 + 5 = 20 from disc centre) | targets never stop inside a disc's danger area |
| Action | 2D velocity (v_x, v_y), each clipped to [−5, 5] | max speed 5 units/step |
| Collision radius | 3 (drone–drone centres < 3; drone–disc surface < 3) | |
| Target radius | 25 | drone "reached" when within 25 of its assigned target |
| Episode end | Any collision, or all drones reached (terminated); 500 steps (truncated) | |
| Success | All drones within 25 of their **assigned** targets, no collision, within 500 steps | same function for every assignment mode (test in `test_env_v4.py`) |

### 2.2 Observation per drone (50 numbers)
| Part | Size | Normalisation |
|---|---|---|
| Own position | 2 | / 500 |
| Own velocity | 2 | / 5 |
| Offset to assigned target | 2 | / 500 |
| 24-ray LiDAR (15° apart, world frame, range 100): distance to nearest disc surface or wall | 24 | / 100 |
| 4 conflict-neighbour slots (relative pos, relative vel, mask), sorted by time to closest approach | 20 | pos / 500, vel / 5 |

Base-paper variants: `teammates='all'` → relative positions of all N−1 teammates (obs 30 + 2(N−1); 44 at 8 drones); `'none'` → 30 (IGAT-style; neighbours via graph attention).

### 2.3 Hungarian assignment
Cost = Euclidean drone–target distance; `scipy.optimize.linear_sum_assignment`; re-solved **every step** (default).
Other modes: `fixed-at-reset` (solved once), `fixed-arbitrary` (drone i → target i; the "no assignment" ablation), `every-k` (Phase 3, K = 50).

### 2.4 Conflict graph (drone–drone)
For a pair i, j: p = p_i − p_j, v = v_i − v_j, t* = −(p·v)/(v·v) (TCPA); DCPA = ‖p + v·clip(t*, 0, H)‖.
Edge if DCPA < 9 (3 × collision radius) and 0 ≤ t* ≤ H, with H = 3 steps.
n_conflict = number of edges of drone i; τ_drone = smallest t* over its edges (H if none).

### 2.5 Hazard time τ (PAH input)
τ = min(τ_drone, τ_obstacle), capped at 3. τ_obstacle = steps until the drone, at its current velocity, reaches a disc's collision boundary (radius 15); 0 if inside, 3 if none ahead.

### 2.6 Rewards (per drone, per step)
- r_progress = (v_i · unit vector to target) / 5
- r_mission = 0.4·r_progress − 0.3·(d_target / 500), plus **+20 to every drone when all have arrived**
- d_min = min(distance to nearest drone centre, distance to nearest disc surface)
- r_safety = −10 if d_min < 3; −(20 − d_min)/(20 − 3) if 3 ≤ d_min < 20; else 0
- Critic target for one-head methods: r = α·r_mission + (1 − α)·r_safety with α = 0.5 (Plain MAPPO and all base-paper methods)
- Evaluation sets the success bonus to 0 (it only affects reward, not the outcome).

### 2.7 Learning (MAPPO, shared by every method)
| Item | Value |
|---|---|
| Actor (shared by drones) | 50 → 64 → 64 (Tanh) → mean of 2D Gaussian; state-independent log-std, clamped to [−4, 1.5] |
| Critic (centralised) | input = all drones' observations concatenated (N × 50); body 64 → 64 (Tanh) |
| Two-head critic (our methods) | same body, two linear heads: V_mission, V_safety |
| Advantages | GAE per reward stream on its own head; each z-normalised over the batch |
| Actor signal | α·z(A_mission) + (1 − α)·z(A_safety); Plain MAPPO: z(A_combined) |
| Loss | PPO-clip actor loss + 0.5·value loss (sum of both heads) − 0.003·entropy (+ PAH loss for MAPPO + PAH) |
| Optimiser | Adam, lr 3·10⁻⁴, one optimiser for all parameters; gradient-norm clip 0.5 |
| PPO | γ 0.99, λ 0.95, clip 0.2, 10 epochs, minibatch 64 drone-steps, rollout 512 steps |
| Budget | 8,000 episodes per run, no curriculum, no warm start, every run from scratch |
| Seeds | training 42–51 (10 per method per stage); tuning seeds 101/102 (never used for results) |

### 2.8 PAH (final, "risk-learning")
- Inputs: τ/3, d_target/707.1, n_conflict/(N − 1) (each in [0, 1]).
- Network 3 → 32 (ReLU) → 1 → sigmoid = predicted risk p ∈ (0, 1).
- α = 0.9 − 0.8·p (so α ∈ [0.1, 0.9]; high risk → safety-weighted).
- Training target: risk = clip(−R_safety / 10, 0, 1), where R_safety = A_safety + V_safety (the drone's safety λ-return).
- Loss: mean squared error (p − risk)², weight 1.0, added to the total loss.
- **α is detached in the actor loss** → no policy-gradient signal reaches PAH.
- Used only during training; at execution the actor alone acts (no run-time cost).

### 2.9 Comparison methods (α source)
| Method | Critic | α |
|---|---|---|
| MAPPO + PAH | two heads | learned (2.8) |
| Fixed-weight MAPPO | two heads | 0.5 |
| Hand-coded τ-rule MAPPO | two heads | 0.1 + 0.8·(τ/3), nothing learned |
| MAPPO + PAH (no assignment) | two heads | learned; `fixed-arbitrary` assignment |
| Plain MAPPO | one head | none (combined reward 0.5/0.5) |
| DA-MAPPO (2D) | one head | assignment every step, all teammates |
| MAPPO | one head | assignment fixed at reset, all teammates |
| IPPO | local critic (own obs) | assignment fixed at reset, all teammates |
| IGAT-style MAPPO | one head | actor: encoder + 2 blocks × 2 graph-attention layers (4 heads, residual + LayerNorm) over the conflict graph; width 64, no dropout; assignment fixed at reset |
| RMAPPO | GRU actor + GRU critic, 16-step chunks | appendix only (did not learn) |

### 2.10 First PAH (v1, flawed — reported as a finding)
- α = clip(0.1 + 0.8·τ/3 + δ, 0.1, 0.9), δ = 0.2·tanh(net(x)), regulariser 0.15·mean(δ²); trained through the actor loss.
- ∂/∂α [α·A_m + (1 − α)·A_s] = A_m − A_s → in danger A_s ≪ 0, so α is pushed **up** (towards the mission).
- Measured: δ = +0.200 (the maximum) for τ < 1 (134 states; Stage 3, seed 42, 100 test episodes).
- Performance: 56.0% vs 86.5% (Hand-coded τ-rule MAPPO), **one seed, training-time evaluation** — must be labelled so.
- Evidence kept in `code/notebooks/v4/02-redesign/runs_pah_v1_flawed/`.

---

## 3. Evaluation protocol
- 200 episodes per model, deterministic (mean action), evaluation seed 7001 → identical 200 layouts for every model.
- Metrics: success, collision, timeout (%); T_ave (steps), L_ave (mean per-drone path) — **successful episodes only**; collision kind (drone–drone / drone–obstacle).
- Statistics: mean over 10 seeds ± 95% half-width; differences with 95% Welch CI (10 vs 10). "Better" = CI above 0.
- Rounding: one decimal, half-up; CIs from unrounded values.
- Reproducibility: all 186 evaluations re-run 2026-10-16 → 186/186 byte-identical.
- Primary question (written before training, `02-redesign/PLAN.md` §5): Stage 3, MAPPO + PAH vs Fixed-weight MAPPO, success. Everything else is secondary; no multiple-comparison correction.
- Training-time numbers (20 episodes, seed 999) are **never** mixed with final numbers.

---

## 4. Final results (source: `code/notebooks/v4/03-base-paper-baselines/output/eval_summary.md`)

### 4.1 Success / collision / timeout (%)
| Method | S2 success | S2 coll. | S2 t/o | S3 success | S3 coll. | S3 t/o |
|---|---|---|---|---|---|---|
| MAPPO + PAH | 86.8 ± 3.8 | 13.2 | 0.0 | 82.7 ± 4.0 | 17.3 | 0.0 |
| Fixed-weight MAPPO | 79.9 ± 2.2 | 20.2 | 0.0 | 74.2 ± 6.1 | 25.8 | 0.1 |
| Hand-coded τ-rule MAPPO | 84.8 ± 3.1 | 15.2 | 0.0 | 71.5 ± 5.9 | 28.6 | 0.0 |
| MAPPO + PAH (no assignment) | 83.5 ± 3.9 | 16.6 | 0.0 | 68.4 ± 7.4 | 31.2 | 0.4 |
| Plain MAPPO | 68.9 ± 3.6 | 31.1 | 0.0 | 44.2 ± 4.7 | 55.8 | 0.1 |
| IGAT-style MAPPO | 73.0 ± 5.4 | 26.2 | 0.9 | 46.8 ± 9.5 | 52.3 | 1.0 |
| DA-MAPPO (2D) | 59.9 ± 2.4 | 40.0 | 0.2 | 28.9 ± 2.7 | 70.5 | 0.7 |
| MAPPO | 55.8 ± 4.2 | 43.4 | 0.9 | 21.9 ± 4.1 | 76.4 | 1.7 |
| IPPO | 57.5 ± 7.4 | 39.7 | 2.9 | 17.1 ± 5.1 | 77.0 | 6.0 |
| RMAPPO (appendix) | not run | | | 0.0 (6 seeds) | 86.3 | 13.7 |

### 4.2 T_ave / L_ave / hits (successful episodes only for T, L)
| Method | S2 T | S2 L | S2 hits D–D / D–O | S3 T | S3 L | S3 hits D–D / D–O |
|---|---|---|---|---|---|---|
| MAPPO + PAH | 54 | 188 | 6 / 258 | 61 | 173 | 16 / 330 |
| Fixed-weight MAPPO | 59 | 201 | 12 / 391 | 76 | 199 | 24 / 492 |
| Hand-coded τ-rule MAPPO | 58 | 190 | 8 / 296 | 73 | 182 | 10 / 561 |
| MAPPO + PAH (no assignment) | 78 | 301 | 76 / 255 | 109 | 342 | 127 / 495 |
| Plain MAPPO | 60 | 194 | 10 / 612 | 63 | 171 | 9 / 1106 |
| IGAT-style MAPPO | 76 | 225 | 50 / 473 | 118 | 312 | 215 / 831 |
| DA-MAPPO (2D) | 68 | 197 | 15 / 784 | 103 | 203 | 51 / 1359 |
| MAPPO | 76 | 209 | 46 / 822 | 113 | 214 | 116 / 1412 |
| IPPO | 101 | 226 | 62 / 731 | 177 | 293 | 242 / 1297 |

### 4.3 MAPPO + PAH minus each method (95% Welch CI)
| vs | Stage 2 | Stage 3 |
|---|---|---|
| Fixed-weight MAPPO | +7.0 [+2.8, +11.1] | **+8.6 [+1.7, +15.4] (primary)** |
| Hand-coded τ-rule MAPPO | +2.0 [−2.6, +6.6] not settled | +11.3 [+4.6, +17.9] |
| MAPPO + PAH (no assignment) | +3.4 [−1.8, +8.5] not settled | +14.3 [+6.3, +22.3] |
| Plain MAPPO | +17.9 [+13.0, +22.8] | +38.5 [+32.8, +44.2] |
| IGAT-style MAPPO | +13.9 [+7.7, +20.0] | +36.0 [+26.0, +45.9] |
| DA-MAPPO (2D) | +26.9 [+22.6, +31.2] | +53.9 [+49.3, +58.4] |
| MAPPO | +31.1 [+25.8, +36.3] | +60.8 [+55.5, +66.1] |
| IPPO | +29.4 [+21.4, +37.3] | +65.6 [+59.6, +71.6] |

Primary: higher on 9 of 10 seed indices. Without seed 42: S3 +7.9 [+0.7, +15.1]; vs τ-rule S3 +12.8 [+5.9, +19.6]; S2 vs Fixed +7.7 [+3.1, +12.2]. On seed 42 alone, new PAH 79.5 < τ-rule 82.0.

### 4.4 Gap breakdown (controlled, roughly additive)
| Step | Stage 2 | Stage 3 |
|---|---|---|
| Conflict-graph observation (DA-MAPPO (2D) → Plain MAPPO) | +9.0 [+5.0, +13.0] | +15.4 [+10.3, +20.4] |
| Two value heads (Plain → Fixed-weight) | +11.0 [+7.0, +14.9] | +30.0 [+22.8, +37.1] |
| PAH learned α (Fixed-weight → MAPPO + PAH) | +7.0 [+2.8, +11.1] | +8.6 [+1.7, +15.4] |

Real-time re-assignment alone (DA-MAPPO (2D) − MAPPO): S2 +4.2 [−0.4, +8.7] not settled; S3 +7.0 [+2.3, +11.6].

### 4.5 Mechanism (α by τ, `02-redesign/output/eval_summary.md`)
MAPPO + PAH α: τ < 1 → 0.13 (S2) / 0.19 (S3); 1 ≤ τ < 2 → 0.25 / 0.32 (τ-rule 0.51); nothing within horizon → 0.85 / 0.81.
Danger signals mostly from obstacles (89% S2 / 80% S3).
Advantage check (`05-mechanism-check/REPORT.md`): corr(A_m, A_s) 0.13–0.28; actor signal vs Plain MAPPO signal 0.92–0.99 → **do not claim PAH works by reshaping the advantage.**

### 4.6 Phase 3 (no retraining; `04-base-paper-experiments/output/phase3_summary.md`, all secondary)
- Density 10–50 discs: every method falls; MAPPO + PAH first at every density (neighbours swap). S3 PAH: 93.5 / 82.7 / 70.3 / 51.3 / 40.4.
- Static targets: every method worse (17/18 settled); PAH loses least (S3 −7.0 vs −15.0). Unexplained — observation only.
- Assignment every 50 steps: −0.7 to −3.8 for all methods.
- Swarm 3→10 (S3 models): PAH −10.0, Fixed −17.4, IGAT-style −44.8; (S2 models: PAH −8.8, Fixed −13.0).
- Loss of separation / episode (S3): PAH 0.63, Fixed 0.55, τ-rule 0.73, IGAT-style 2.64 → PAH **not** safer by this metric.
- LiDAR noise σ ≤ 0.1: ≤ ~3 points lost (PAH 82.7 → 80.8).
- Decision time: PAH = Fixed-weight 0.04–0.05 ms/step; IGAT-style ~6×.
- PAH − Fixed CI above 0 in 31/31 settings (same seeds — not independent); weakest N = 3: S2 +3.5, S3 +4.8 [+0.1, +9.5].

### 4.7 Compute (from `wall_time.json`, 4–6 runs in parallel on Apple M3 laptop, minutes min/mean/max)
S2: Plain 9/12/15 · Fixed 15/17/20 · τ-rule 12/16/19 · PAH 14/16/18 · no-assign 18/20/22 · DA-MAPPO 10/15/19 · MAPPO 16/18/20 · IPPO 17/19/23 · IGAT 41/42/43.
S3: Plain 14/16/20 · Fixed 21/26/31 · τ-rule 24/29/36 · PAH 25/30/37 · no-assign 29/34/39 · DA-MAPPO 18/25/31 · MAPPO 22/25/34 · IPPO 31/39/46 · IGAT 60/70/78 · RMAPPO 213/247/257.

---

## 5. Preliminary study (v3) — only what the thesis needs (1–2 pages)
- v3: point obstacles, 4-direction clearances, τ from drones only, one shared critic.
- Result: α source made ≤ 2 points difference (S2: 89.2 / 87.5 / 89.5, 5 seeds; S3 one seed). No assignment: −20.5 (S3, one seed).
- Diagnostics (`00-diagnostics/README.md`): 94–100% of collisions with obstacles; PAH's τ blind to obstacles; actor signal 95–100% equal to plain combined advantage; Plain MAPPO 89.9 vs Fixed 88.2 (laptop, 5 seeds).
- → the four v4 changes (discs, LiDAR, obstacle-aware τ, two heads).
- Tuning (Plain MAPPO only, seeds 101/102): danger radius 9 → 20, collision penalty 1 → 10, density 10/20 discs. A hand-coded LiDAR rule reached 82% with no obstacle collisions in the dense Stage 2 setting → task solvable.
**Leave out:** code bugs, Kaggle/laptop, prior-coefficient sweeps, two-head-critic attempts in v3, reward trial-and-error, internal reviews.

---

## 6. Deviations from the synopsis (Chapter 3 table)
| Synopsis | Final | Reason |
|---|---|---|
| PAH trained jointly through the policy gradient | Trained by regression on observed safety cost; no actor gradient | Policy-gradient α biased against safety (2.10) |
| "No parameters added to the critic" | Two value heads | Safety advantage must be a real safety signal (§5) |
| τ = drone time-to-collision | τ = min(drone, obstacle) | Obstacles caused most collisions |
| 4-direction obstacle readings | 24-ray LiDAR | Same |
| 4-stage curriculum | No curriculum; each stage from scratch; Stage 4 = Phase 3 swarm 3–10 (test only) | Identical training for all methods; after the environment fix Plain MAPPO learned without a curriculum. (The only curriculum test ran before the bug fix, so it is not evidence either way — do not cite it.) |
| PyBullet | Custom 2D environment | Question is about α, not flight dynamics; supervisor's verbal OK (**no written record**) |
| 4 baselines | 9 methods (+ RMAPPO appendix) | Base papers' methods trained in the same environment |
| 3 swarm sizes × 3 densities | One factor at a time: density 10–50, swarm 3–10 | Wider ranges |
| Metric: target reassignments per episode | **Not measured** | Limitation |

---

## 7. Literature available (PDFs in `bin/`)
Verified from first pages 2026-11-30:

| Synopsis ref | Paper | Status |
|---|---|---|
| [1] | Tang, Liang, Li, *Drones* 8(2):60, 2024 | PDF ✓ |
| [2] | Kong, Zhou, Li, Wang, *Front. Neurorobot.* 17:1302898 (published 22 Jan 2024) | PDF ✓ |
| [3] | Jarray et al., *Procedia Comput. Sci.* 270:692–702, 2025 (KES 2025) | PDF ✓ |
| [4] | Zhang et al., *Chinese J. Aeronautics* 38(9):103484, 2025 | PDF ✓ |
| [5] | Poudel & Moh, *Internet of Things* 37:101930, 2026 | HTML only — verify details |
| [6] | Xu et al., arXiv:2505.08448 (v2, 18 Mar 2026) | PDF ✓ |
| [7] | **Z. Wang** et al., RALLY, *IEEE OJVT* 6, 2025, doi 10.1109/OJVT.2025.3610852 | PDF ✓ — **synopsis wrongly says "Y. Wang"** |
| [8] | M. S. Khan, M. J. Khan, M. Sharif, S. Yasmin, *IEEE Access* 14, 2026, doi 10.1109/ACCESS.2026.3683900 | PDF ✓ |
| [9] | Rezaee et al., IGAT-MARL, *Appl. Soft Comput.* 197:115145, 2026 | PDF ✓ (base paper) |
| [10] | Sheng, Xie, Liu, Li, DA-MAPPO, *IEEE IoT J.*, doi 10.1109/JIOT.2026.3686066 | PDF ✓ (base paper; 3D Gazebo) |
| [11] | Govinda, Brik, Harous, *IEEE T-ITS* 26(7), 2025 | PDF ✓ |
| [12]–[25] | DQN, Double DQN, Dueling, PER, PPO, MADDPG, TD3, QMIX, Mean-field, MAPPO, VDN, Aggarwal & Kumar, Oliehoek & Amato, Gronauer & Diepold | no PDFs; classic — verify bibliographic details |
| extra | Shen et al., *Defence Technology* 56:142–159, 2026 (adaptive collision avoidance) | PDF ✓ (`bin/92`) — candidate |
| extra | Yan et al., STAAC, *IEEE T-ITS* 26(2):1769–, 2025 (flocking, attention) | PDF ✓ (`bin/93`) — candidate |

**References still needed for things we actually use** (verify before citing): Hungarian method (Kuhn 1955; Munkres 1957), GAE (Schulman et al. 2016), graph attention networks (Veličković et al. 2018), IPPO (de Witt et al. 2020), Welch's t-test (Welch 1947), constrained / safe RL (e.g. Altman 1999; Achiam et al. 2017; García & Fernández 2015), multi-objective RL (e.g. Roijers et al. 2013; Hayes et al. 2022), reward shaping (Ng et al. 1999), CPA/DCPA in collision avoidance.

---

## 8. Figures available (need thesis versions)
- Main results: `03-base-paper-baselines/output/figures/fig1–fig8` (success, PAH vs each method, gap, outcomes, learning curves, ranking vs paper, difficulty vs paper, gain over MAPPO).
- Phase 1b: `02-redesign/output/fig1–3` (success/collision, time/path, α by τ).
- Phase 3: `04-base-paper-experiments/output/figures/p3_fig1–8`, `p3_cmp1–4`.
- Diagnostics (v3): `00-diagnostics/output/*_check.png`, `01-plain-mappo-check/output/plain_mappo_check.png`.
- Presentation-only: `presentation/v1/images/env_illustration.png` (real Stage 3 layout), `v3_alpha_tie.png`.
- **Problem:** the figures have a title and footnote drawn inside the image (presentation style). Thesis figures must have no title inside (caption goes under the figure in Word), consistent font, ≤ text width. → regenerate from the same scripts with a "thesis" style. Pipeline diagram and PAH diagram exist only as PowerPoint shapes → redraw.

---

## 9. Open items to settle before / while writing
1. Ayesha: submission semester, external examiner, HoD name, faculty name confirmation.
2. Written supervisor approval of the 2D environment and the redesign — not in the repo.
3. Fix synopsis reference [7] author; verify [5]; verify classic references.
4. RMAPPO: appendix (current decision).
5. Fresh-seed replication: not run → stated as a limitation / future work.
6. Equations in Word: LaTeX → MathML → Word's own `mathml2omml.xsl` (found in Microsoft Word.app) → native, editable Word equations. Needs the small Python package `latex2mathml` in the venv (ask before installing).
7. `sandbox/CLAUDE.md` still describes PAH as weighting the **reward** (`r = α·r_m + (1−α)·r_s`) — outdated; the thesis must describe the final design (α weights the advantages; PAH learns risk).
8. Do not call obstacle placement "Poisson disk sampling" (old docs); describe it as rejection sampling with minimum separation.
9. Time unit is a simulation step (no seconds defined) — write "steps" and "units", not seconds.
