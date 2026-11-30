# Results and Discussions {#ch:results}

This chapter presents the results in the order in which they answer the research questions. @sec:prelim summarizes the first version of the framework and the diagnostic checks that led to the final design, and @sec:bias explains why the first PAH was biased against safety. @sec:main gives the main comparison of all methods, @sec:primary the primary result, @sec:components the contribution of each component and @sec:alpha how the learned weight behaves. @sec:vsbase compares the results with the DA-MAPPO paper, and @sec:experiments repeats the base papers' experiments on the trained models. The chapter ends with a discussion of what the results mean and a list of their limits.

All numbers in @sec:main to @sec:experiments come from the final evaluation described in @sec:evaluation: 200 deterministic episodes per model with evaluation seed 7001, ten training seeds per method and stage, means with 95% confidence intervals, and differences with 95% Welch intervals.

## Preliminary Study and Diagnostics {#sec:prelim}

The first version of the framework followed the synopsis closely. Obstacles were points rather than discs, each drone sensed obstacles through four distances along the coordinate axes, the time to collision that fed the PAH came only from the drone conflict graph, and a single critic estimated the value of the combined reward. The PAH of this version added a small learned correction to a time-based formula and was trained through the policy gradient.

Three ways of choosing the weight were trained in this version: a fixed weight of 0.5, the hand-coded τ-rule and the learned PAH. @fig:v3 shows the result. With five drones and five seeds the three methods reached 89.2, 87.5 and 89.5% success, and with eight drones and one seed 73.5 and 72.0%. The choice of weight changed the success rate by two points or less. Removing the assignment mechanism, in contrast, lowered the success rate with eight drones from 72.0 to 51.5%.

![Results of the first version. (a) Stage 2: five drones, five point obstacles, mean and standard deviation over five seeds. (b) Stage 3: eight drones, ten point obstacles, one seed, 95% confidence interval over 200 test episodes.](v3_first_version.png){#fig:v3 w=5.77}

Rather than tuning the weight further, a set of diagnostic checks was run on the trained models without any new training. They gave four findings, summarized in @tab:diag.

Table: Findings of the diagnostic checks on the first version {#tab:diag w=2.4,3.4}
| Check | Finding |
|---|---|
| What did the drones collide with? | 94 to 100% of collisions in the three main methods were with obstacles, not with other drones |
| What could the PAH see? | Its time to collision came only from the drone conflict graph, so it was blind to the main source of danger |
| How often was the safety reward active? | On 0.2 to 1.7% of drone steps during training; the conflict graph reported a conflict on at most 0.4% |
| Did the weight change the learning signal? | The weighted advantage correlated 0.95 to 1.00 with the plain combined advantage for every method |

The last finding was confirmed directly. When the weighting was removed altogether, so that the actor learned from the plain combined advantage, the success rate with five drones did not fall: Plain MAPPO reached 89.9% and the fixed weight 88.2% in the same five seeds on the same hardware.

The conclusion was that the first version gave the weight nothing to decide. The danger came from obstacles that the PAH could not see, the obstacle sensing was coarse, and with one critic the two advantages were nearly the same signal. The final design changed exactly these points: obstacles became discs with a size, the four axis distances were replaced by a 24-ray range sensor, the hazard time was extended to obstacles, and the critic received a separate safety head (@ch:methods).

Before training the final methods, the task was checked to be solvable. A hand-written rule that steers away from the nearest obstacle seen by the range sensor reached 82% success without any obstacle collision in a dense five-drone setting, and Plain MAPPO clearly beat a policy that flies straight to the target (61.5 to 71% against 36.5% with five drones, and 42 to 53.5% against 10% with eight drones, on the tuning seeds). The remaining failures of the learning methods are therefore failures of learning, not of the environment.

## The First PAH Was Biased Against Safety {#sec:bias}

When the final environment and critic were in place, the first PAH design was trained again with ten seeds. Its first finished run, at Stage 3, did poorly in the training-time checks: 56.0% success against 86.5% for the hand-coded τ-rule in the same seed. This is a single seed measured during training and is reported only to show the size of the problem. To see what the PAH had learned, its final model was run for 100 test episodes and its learned correction was recorded in every state. When a collision was less than one step away ($\tau < 1$, 134 states) the correction was $+0.200$, the largest value the design allowed. It was $+0.198$ for $1 \le \tau < 3$ and $-0.080$ when nothing was ahead. In other words, the PAH pushed the weight towards the mission exactly when danger was highest.

The reason follows from the actor's objective. With the weighted advantage of @eq:mixed, the derivative of the advantage with respect to the weight is

$$ \frac{\partial \tilde{A}_{i,t}}{\partial \alpha_{i,t}} = z(\hat{A}^{m}_{i,t}) - z(\hat{A}^{s}_{i,t}) $$ {#eq:biasgrad}

When the PAH is trained through the policy gradient, it moves $\alpha$ in the direction that increases the surrogate objective, which in effect means towards whichever advantage is larger. In dangerous states the safety advantage is strongly negative because a collision may follow, so the mission advantage is the larger one and the gradient raises $\alpha$. The more dangerous the state, the stronger this push. A weight that is learned through the policy objective is therefore biased against safety by construction, whatever the network. The same effect had been seen in the first version, where it was weaker because the safety advantage was hardly separate from the mission advantage; the two value heads made it visible.

This is the reason for the one change to the PAH compared with the synopsis. The final PAH keeps the same three inputs and the same small network, but it predicts the risk of a safety cost and learns it by regression on the observed safety returns, with no gradient from the actor loss (@sec:pah). The change was made once, on the basis of @eq:biasgrad, and was checked only on synthetic data and a short 300-episode trial run before all final runs were trained. The first design was kept as a documented finding; its runs are stored with the other results.

## Comparison of All Methods {#sec:main}

@tab:main and @fig:main give the success, collision and timeout rates of all nine methods at both stages. MAPPO + PAH has the highest success rate at both stages, 86.8% with five drones and 82.7% with eight drones, and also the lowest collision rate. Timeouts are rare for every method except IPPO, so almost every failure is a collision.

Table: Success, collision and timeout rates (%), mean over 10 seeds with 95% half-width for success {#tab:main w=2.0,1.1,0.75,1.0,1.1,0.75,1.0}
| Method | S2 success | S2 coll. | S2 timeout | S3 success | S3 coll. | S3 timeout |
|---|---|---|---|---|---|---|
| MAPPO + PAH | **86.8 ± 3.8** | 13.2 | 0.0 | **82.7 ± 4.0** | 17.3 | 0.0 |
| Fixed-weight MAPPO | 79.9 ± 2.2 | 20.2 | 0.0 | 74.2 ± 6.1 | 25.8 | 0.1 |
| Hand-coded τ-rule MAPPO | 84.8 ± 3.1 | 15.2 | 0.0 | 71.5 ± 5.9 | 28.6 | 0.0 |
| MAPPO + PAH (no assignment) | 83.5 ± 3.9 | 16.6 | 0.0 | 68.4 ± 7.4 | 31.2 | 0.4 |
| Plain MAPPO | 68.9 ± 3.6 | 31.1 | 0.0 | 44.2 ± 4.7 | 55.8 | 0.1 |
| IGAT-style MAPPO | 73.0 ± 5.4 | 26.2 | 0.9 | 46.8 ± 9.5 | 52.3 | 1.0 |
| DA-MAPPO (2D) | 59.9 ± 2.4 | 40.0 | 0.2 | 28.9 ± 2.7 | 70.5 | 0.7 |
| MAPPO | 55.8 ± 4.2 | 43.4 | 0.9 | 21.9 ± 4.1 | 76.4 | 1.7 |
| IPPO | 57.5 ± 7.4 | 39.7 | 2.9 | 17.1 ± 5.1 | 77.0 | 6.0 |
Note: S2 = Stage 2 (5 drones, 10 obstacles); S3 = Stage 3 (8 drones, 20 obstacles). RMAPPO is not included because it did not learn under the shared settings (@app:rmappo).

![Mission success of every method. Markers are means over ten seeds, bars 95% confidence intervals and small dots the individual seeds; the mean is also given on the right. Methods are ordered by Stage 3 success.](main_success.png){#fig:main w=5.77}

The four base-paper methods are all clearly below the proposed framework. The order among them, with the IGAT-style method first, DA-MAPPO (2D) next and MAPPO and IPPO last, already shows the value of two parts of the framework: the conflict graph, which only the IGAT-style method uses, and real-time assignment, which DA-MAPPO (2D) has and MAPPO and IPPO lack.

@tab:time gives the time and path measures. MAPPO + PAH also finishes fastest at Stage 3, with 61 steps against 76 for the fixed weight. Without any assignment mechanism the path of a successful episode is twice as long (342 against 173 units), because drones keep following targets that have moved far away instead of switching to closer ones. These measures are computed on successful episodes only, so for methods with low success they rest on few episodes.

Table: Time, path length and collision types {#tab:time w=2.3,0.7,0.7,1.1,0.7,0.7,1.1}
| Method | S2 T | S2 L | S2 hits D, O | S3 T | S3 L | S3 hits D, O |
|---|---|---|---|---|---|---|
| MAPPO + PAH | 54 | 188 | 6, 258 | 61 | 173 | 16, 330 |
| Fixed-weight MAPPO | 59 | 201 | 12, 391 | 76 | 199 | 24, 492 |
| Hand-coded τ-rule MAPPO | 58 | 190 | 8, 296 | 73 | 182 | 10, 561 |
| MAPPO + PAH (no assignment) | 78 | 301 | 76, 255 | 109 | 342 | 127, 495 |
| Plain MAPPO | 60 | 194 | 10, 612 | 63 | 171 | 9, 1106 |
| IGAT-style MAPPO | 76 | 225 | 50, 473 | 118 | 312 | 215, 831 |
| DA-MAPPO (2D) | 68 | 197 | 15, 784 | 103 | 203 | 51, 1359 |
| MAPPO | 76 | 209 | 46, 822 | 113 | 214 | 116, 1412 |
| IPPO | 101 | 226 | 62, 731 | 177 | 293 | 242, 1297 |
Note: T = average steps and L = average path length per drone (units), on successful episodes only. Hits: number of drone to drone (D) and drone to obstacle (O) collisions over all 2,000 test episodes of a method.

@fig:outcomes shows how the Stage 3 episodes end. For every method most failures are obstacle collisions, which confirms that obstacles remain the main difficulty even after the redesign. MAPPO + PAH has the fewest of them.

![How the Stage 3 test episodes end, for each method (2,000 episodes per method). Numbers are shares in percent; shares below 8% are not labelled.](main_outcomes.png){#fig:outcomes w=5.77}

## Primary Result {#sec:primary}

The primary question asked whether, with eight drones, MAPPO + PAH reaches a higher success rate than Fixed-weight MAPPO. The difference is **+8.6 percentage points, with a 95% confidence interval from +1.7 to +15.4**. The whole interval lies above zero, so by the rule fixed before training the answer is yes. MAPPO + PAH was higher than the fixed weight for 9 of the 10 seed indices. The interval is wide, and its lower end is small: the data support a gain somewhere between about 2 and 15 points, not a precise gain of 8.6.

@fig:forest and @tab:secondary give the difference between MAPPO + PAH and every other method. These comparisons are secondary and were not corrected for multiple testing. With five drones the gain over the fixed weight is similar, +7.0 [+2.8, +11.1]. The learned weight beats the hand-coded τ-rule clearly with eight drones, +11.3 [+4.6, +17.9], but not with five, where the difference of +2.0 has an interval from −2.6 to +6.6 and is not settled.

![Difference in success between MAPPO + PAH and each other method, with 95% Welch confidence intervals. A filled marker means the interval lies entirely above zero; an open marker means the difference is not settled. The diamond marks the primary comparison. The numbers are given in @tab:secondary.](main_forest.png){#fig:forest w=5.77}

Table: MAPPO + PAH minus each method, success in percentage points with 95% Welch intervals {#tab:secondary w=2.4,1.9,1.9}
| Compared with | Stage 2 | Stage 3 |
|---|---|---|
| Fixed-weight MAPPO | +7.0 [+2.8, +11.1] | **+8.6 [+1.7, +15.4] (primary)** |
| Hand-coded τ-rule MAPPO | +2.0 [−2.6, +6.6], not settled | +11.3 [+4.6, +17.9] |
| MAPPO + PAH (no assignment) | +3.4 [−1.8, +8.5], not settled | +14.3 [+6.3, +22.3] |
| Plain MAPPO | +17.9 [+13.0, +22.8] | +38.5 [+32.8, +44.2] |
| IGAT-style MAPPO | +13.9 [+7.7, +20.0] | +36.0 [+26.0, +45.9] |
| DA-MAPPO (2D) | +26.9 [+22.6, +31.2] | +53.9 [+49.3, +58.4] |
| MAPPO | +31.1 [+25.8, +36.3] | +60.8 [+55.5, +66.1] |
| IPPO | +29.4 [+21.4, +37.3] | +65.6 [+59.6, +71.6] |

Because the first PAH's problem was noticed on seed 42, one may ask whether the final design was shaped by that seed. @tab:seed42 repeats the main comparisons without seed 42. The results hardly change. On seed 42 itself the final PAH reached 79.5% at Stage 3, slightly below the hand-coded τ-rule with 82.0%, so the design was not tuned to win that seed.

Table: Main comparisons with and without seed 42 {#tab:seed42 w=2.8,1.6,1.6}
| Comparison | Seeds 42 to 51 | Seeds 43 to 51 |
|---|---|---|
| Stage 3, MAPPO + PAH minus Fixed-weight MAPPO | +8.6 [+1.7, +15.4] | +7.9 [+0.7, +15.1] |
| Stage 3, MAPPO + PAH minus Hand-coded τ-rule MAPPO | +11.3 [+4.6, +17.9] | +12.8 [+5.9, +19.6] |
| Stage 2, MAPPO + PAH minus Fixed-weight MAPPO | +7.0 [+2.8, +11.1] | +7.7 [+3.1, +12.2] |

## Contribution of Each Component {#sec:components}

The distance between MAPPO + PAH and DA-MAPPO (2D) at Stage 3 is large, 53.9 points, but most of it does not come from the PAH. Because the methods differ from each other one component at a time, the gap can be split into steps, shown in @fig:gap and @tab:gap. Replacing the raw positions of all teammates with the conflict graph features gives +15.4 points; adding the separate safety value head and the weighted advantage with a fixed weight gives +30.0 points; and replacing the fixed weight with the PAH gives the last +8.6 points. The steps are only roughly additive, because the components may interact. The contribution of the PAH itself is therefore the primary +8.6 points, not the whole gap.

![The gap between DA-MAPPO (2D) and MAPPO + PAH split into controlled steps, each changing one component. The number above each step is its effect with the 95% Welch interval.](main_gap.png){#fig:gap w=5.77}

Table: Controlled steps from DA-MAPPO (2D) to MAPPO + PAH {#tab:gap w=2.0,2.0,1.4,1.4}
| Component | From and to | Stage 2 | Stage 3 |
|---|---|---|---|
| Conflict graph observation | DA-MAPPO (2D) to Plain MAPPO | +9.0 [+5.0, +13.0] | +15.4 [+10.3, +20.4] |
| Two value heads | Plain MAPPO to Fixed-weight MAPPO | +11.0 [+7.0, +14.9] | +30.0 [+22.8, +37.1] |
| Learned weight (PAH) | Fixed-weight MAPPO to MAPPO + PAH | +7.0 [+2.8, +11.1] | +8.6 [+1.7, +15.4] |

The assignment mechanism is measured in two ways. Removing it completely from MAPPO + PAH, so that drone $i$ always follows target $i$, costs 14.3 points at Stage 3 [+6.3, +22.3] but only 3.4 points at Stage 2, which is not settled. Comparing assignment at every step with assignment fixed at the start, using the base-paper agent, DA-MAPPO (2D) minus MAPPO, gives +7.0 [+2.3, +11.6] at Stage 3 and +4.2 [−0.4, +8.7], not settled, at Stage 2. Real-time assignment therefore helps, and it helps more when there are more drones and more targets to swap.

## How the Learned Weight Behaves {#sec:alpha}

@fig:alpha shows the weight that each method uses, grouped by the hazard time of the state. The learned weight follows the danger: it is about 0.13 (Stage 2) and 0.19 (Stage 3) when a collision is less than one step away, and about 0.85 and 0.81 when nothing is ahead. Between these, at one to two steps from a collision, the PAH already uses 0.25 and 0.32, while the hand-coded rule still uses 0.51. The learned weight thus turns towards safety earlier than the formula, which is plausible given what it learns: the observed safety cost often follows a situation by more than one step. Most danger signals came from obstacles, 89% at Stage 2 and 80% at Stage 3, which shows that extending the hazard time to obstacles was necessary.

![The weight α used by each method in states grouped by the hazard time τ. Markers are means over ten seeds and bars 95% confidence intervals.](alpha_by_tau.png){#fig:alpha w=5.77}

A further check asked whether the PAH works by changing the direction of the actor's learning signal. For 80 trained two-head models the advantages were recomputed on training-style batches. The mission and safety advantages were only weakly correlated (0.13 to 0.28), so the two heads carry different information. However, the weighted advantage of every method remained 92 to 99% correlated with the plain combined advantage, and how close a method's signal was to the plain one did not track its success. This check therefore does not explain where the gain of the PAH comes from, and this thesis does not claim that the PAH works by reshaping the advantage. A plausible explanation, not tested here, is that the small part of the signal that the weight does change falls exactly on the rare dangerous states that decide whether an episode ends in a collision.

The learning curves in @fig:curves show the same order as the final results during training. They come from the training-time checks (20 episodes every 100 training episodes, a different evaluation seed), so their levels differ from the final numbers and they are shown for their shape only.

![Learning curves of five methods: mean of ten seeds with 95% bands, running mean over 500 episodes, from the training-time checks.](learning_curves.png){#fig:curves w=5.77}

## Comparison with the DA-MAPPO Paper {#sec:vsbase}

The numbers reported in the DA-MAPPO paper [@sheng2026] cannot be compared directly with ours. That study used a three-dimensional simulator with three drones, 30 to 50 obstacles, a different sensor, a curriculum and about three million training steps; ours uses two dimensions, five or eight drones, 10 or 20 obstacles, no curriculum and 8,000 episodes. Our DA-MAPPO (2D) reaches 28.9% at Stage 3, whereas the paper's DA-MAPPO reaches 90% in its hardest environment. The difference reflects the setting and the training budget, not the quality of either implementation.

What can be compared is the pattern. @fig:rank places the ranking in the paper's hardest environment next to our Stage 3. In both studies dynamic assignment is above rigid assignment, IPPO is the weakest learning method, and MAPPO is between them. In our environment MAPPO + PAH is above all of the base-paper methods. A comparison that does not depend on the absolute level is the gain over MAPPO, which is positive for DA-MAPPO in both studies.

![Ranking of methods (a) in the hardest environment of the DA-MAPPO paper, with three drones and 50 obstacles, and (b) in our Stage 3. Methods that appear in both studies have the same colour; the others are light grey.](rank_vs_paper.png){#fig:rank w=5.77}

## Repeated Experiments from the Base Papers {#sec:experiments}

The base papers study more than one setting. DA-MAPPO varies the obstacle density, uses static and moving targets and updates the assignment every 50 steps in an ablation; IGAT-MARL varies the number of aircraft and reports the loss of separation and the number of active graph edges. These experiments were repeated on our trained models without any retraining: the same 180 models (RMAPPO excluded) were tested on 200 episodes with one test condition changed at a time. Because the models were trained in one setting, every method is expected to do worse in the others; what matters is how they compare. All results in this section are secondary. @tab:experiments summarizes them.

Table: Summary of the repeated base-paper experiments {#tab:experiments w=1.4,1.3,1.6,2.4}
| Experiment | Source | Changed at test time | Result |
|---|---|---|---|
| Obstacle density | DA-MAPPO | 10 to 50 discs | Every method falls; MAPPO + PAH is first at every density |
| Static targets | DA-MAPPO | Targets do not move | Every method does worse; MAPPO + PAH loses least |
| Assignment every 50 steps | DA-MAPPO | Assignment updated every 50 steps | Small loss for every method, 0.7 to 3.8 points |
| Swarm size | IGAT-MARL | 3 to 10 drones | MAPPO + PAH loses least |
| Loss of separation, edges | IGAT-MARL | Measured at the trained setting | MAPPO + PAH not lower than the fixed weight |
| Range sensor noise | Added | Noise up to 10% of the range | At most about 3 points lost |
| Decision time | Added | Time per step | PAH adds no cost; IGAT-style about six times slower |

### Obstacle Density

@fig:density shows the success rate when the number of discs changes from 10 to 50. Every method falls as obstacles are added. MAPPO + PAH is first at every density in both stages; at Stage 3 it goes from 93.5% at 10 discs through 82.7% at 20 to 40.4% at 50, while the methods without a conflict graph (DA-MAPPO (2D), MAPPO and IPPO) fall to about 2 to 3%. The methods just behind MAPPO + PAH change places at some densities, but only where their intervals overlap. Its lead over the fixed weight stays between +7.0 and +11.3 points at Stage 2 and is above zero at every density.

![Success rate against obstacle density for the Stage 2 and Stage 3 models. Shaded bands are 95% confidence intervals for MAPPO + PAH and Fixed-weight MAPPO; the dotted line marks the training density.](density.png){#fig:density w=5.77}

### Static Targets

In the DA-MAPPO paper static targets are the easier case. In our tests every method does worse when the targets stop moving, and the drop is settled for 17 of the 18 combinations of method and stage (@fig:static). MAPPO + PAH loses the least, 7.0 points at Stage 3 against 15.0 for the fixed weight, so its lead grows to +16.6 [+7.8, +25.4]. The reason was not tested. A plausible explanation is that the policies, trained only on moving targets, learned to rely on the targets' drift. The two studies also mean different things by dynamic targets: in DA-MAPPO targets swap places, while ours drift continuously. This result is reported as an observation, without a tested explanation.

![Success with moving targets (trained setting, open circles) and static targets (filled circles). The number on the right is the change in points; (ns) marks a change whose 95% paired interval includes zero.](static_targets.png){#fig:static w=5.77}

### Assignment Every 50 Steps

When the assignment is updated only every 50 steps instead of every step, every method that was trained with real-time assignment loses a little, between 0.7 and 3.8 points (@fig:assign50). The lead of MAPPO + PAH over the fixed weight remains, +6.6 at Stage 2 and +7.7 at Stage 3. Real-time reassignment therefore helps, but in our setting its effect is modest, smaller than in the DA-MAPPO paper.

![Success with assignment every step (trained setting, open circles) and every 50 steps (filled circles), with the change in points on the right.](assign_every_50.png){#fig:assign50 w=5.77}

### Swarm Size

The actor of the methods that use the conflict graph does not depend on the number of drones, so the same model can be tested with three to ten drones. @fig:swarm shows the results; MAPPO, DA-MAPPO (2D) and IPPO observe all teammates and cannot be run at another swarm size without retraining. From three to ten drones, the Stage 3 model of MAPPO + PAH loses 10.0 points (90.5 to 80.5%), the fixed weight 17.4 points and the IGAT-style method 44.8 points. The Stage 2 models, trained with five drones, show the same order, with losses of 8.8 points for MAPPO + PAH and 13.0 for the fixed weight. The second objective of the synopsis is thus answered: performance falls as the number of interacting drones grows, and it falls least for the proposed framework.

![Success against the number of drones for the Stage 2 and Stage 3 models. Shaded bands are 95% confidence intervals for MAPPO + PAH and Fixed-weight MAPPO.](swarm_success.png){#fig:swarm w=5.77}

### Loss of Separation and Active Edges

The loss of separation of IGAT-MARL counts how often two drones come closer than three collision distances. @tab:los gives it together with the number of active conflict edges. MAPPO + PAH does not have fewer near misses than the fixed weight or the hand-coded rule: at Stage 3 it has 0.63 per episode against 0.55 and 0.73. The IGAT-style method has far more, 2.64. Both measures grow with the number of drones for every method (@fig:los), as in the IGAT-MARL paper. The advantage of MAPPO + PAH is therefore in mission success, not in keeping drones further apart, which agrees with the finding that most failures are obstacle collisions.

Table: IGAT-MARL measures at the trained setting {#tab:los w=2.3,0.9,0.9,0.9,0.9}
| Method | S2 LoS per episode | S2 edges per step | S3 LoS per episode | S3 edges per step |
|---|---|---|---|---|
| MAPPO + PAH | 0.17 | 0.0012 | 0.63 | 0.0044 |
| Fixed-weight MAPPO | 0.25 | 0.0019 | 0.55 | 0.0061 |
| Hand-coded τ-rule MAPPO | 0.22 | 0.0013 | 0.73 | 0.0035 |
| MAPPO + PAH (no assignment) | 0.73 | 0.0130 | 1.85 | 0.0275 |
| Plain MAPPO | 0.24 | 0.0018 | 0.34 | 0.0040 |
| IGAT-style MAPPO | 0.79 | 0.0048 | 2.64 | 0.0163 |
| DA-MAPPO (2D) | 0.33 | 0.0028 | 0.70 | 0.0052 |
| MAPPO | 0.51 | 0.0041 | 1.30 | 0.0108 |
| IPPO | 0.61 | 0.0048 | 2.89 | 0.0120 |
Note: these values are descriptive; no confidence intervals were computed for them.

![Loss of separation per episode against the number of drones.](swarm_los.png){#fig:los w=5.77}

### Sensor Noise and Decision Time

Gaussian noise was added to every range reading, with a standard deviation of up to 10% of the sensor range. No method lost more than about three points, MAPPO + PAH went from 82.7 to 80.8% at Stage 3, and its lead over the fixed weight stayed at +8.5 to +8.7 points (@fig:noise).

![Stage 3 success against the standard deviation of the range sensor noise.](noise.png){#fig:noise w=5.77}

The time to compute the actions of the whole swarm in one step was measured on one laptop processor thread (@fig:timing). MAPPO + PAH and the fixed weight need the same time, 0.04 to 0.05 milliseconds per step, because the PAH is not used during execution. The IGAT-style method, whose actor runs graph attention, takes about six times longer. The environment step and the conflict graph are not included, and the absolute values depend on the machine.

![Decision time per step for the whole swarm against the number of drones, with 95% bands.](timing.png){#fig:timing w=4.3}

### The Lead over the Fixed Weight in All Settings

@fig:lead collects the lead of MAPPO + PAH over the fixed weight in all 31 test settings of this section, 14 at Stage 2 and 17 at Stage 3, covering obstacle density, static targets, assignment every 50 steps, swarm size and sensor noise. The 95% interval lies above zero in all 31. The lead is smallest with three drones (+3.5 at Stage 2 and +4.8 at Stage 3), where there are few conflicts to resolve, and it tends to grow as the task gets harder. These 31 results use the same ten seeds, so they are not independent confirmations; they show that the lead is not tied to one test condition.

![Lead of MAPPO + PAH over Fixed-weight MAPPO in every test setting, with 95% Welch intervals.](lead_all_settings.png){#fig:lead w=5.77}

## Discussion {#sec:discussion}

The results answer the four research questions as follows. With eight drones, MAPPO with a learned weight reaches a higher success rate than the same agent with a fixed weight, by 8.6 points with an interval from 1.7 to 15.4. The learned weight beats a hand-coded time-to-collision rule clearly with eight drones but not with five. The conflict graph observation and the separate safety value head contribute more to the final success than the learned weight itself, and real-time assignment matters most when there are many drones. Trained in the same environment, the base-paper methods all rank below the proposed framework, in an order that agrees with the DA-MAPPO paper, and the lead over the fixed weight holds across denser obstacles, different swarm sizes, static targets, a slower assignment and sensor noise.

Three points deserve comment. The first concerns how to learn a weight between objectives. The obvious design, letting the weight follow the same policy gradient as the actor, does not work: @eq:biasgrad shows that it pushes the weight towards the larger advantage, which in danger is the mission advantage. The bias was hidden in the first version because the two advantages were almost the same signal; it appeared as soon as the critic separated them. Learning the weight from predicted risk, outside the policy objective, avoids the bias and keeps what the synopsis intended, a weight that depends on the situation and is learned from experience.

The second point concerns the size of the effect. The PAH is a small part of the framework, and its contribution is modest compared with the conflict graph and the safety head. This is consistent with the DA-MAPPO ablation, where information in the observation decided whether the task could be solved at all, and it means that the claim of this thesis rests on a combination of components, of which the learned weight is the last one. The gain of the learned weight grows with the difficulty of the task: it is smallest with three drones and larger with more drones and more obstacles, which fits the idea that arbitration matters most when mission and safety disagree often.

The third point concerns what the PAH does not do. It does not reduce near misses between drones, and the advantage check could not show how it changes the learning signal. The PAH affects how the actor learns from rare dangerous states, and its effect shows in the success rate, mostly through fewer obstacle collisions. A more detailed analysis of the states where the learned weight differs from the fixed one would be needed to explain the mechanism fully.

## Limitations {#sec:limitations}

The results have the following limits, which should be kept in mind when reading them.

- The interval of the primary result is wide, and its lower end is +1.7 points. The comparison has not yet been repeated on a fresh set of seeds.
- Only the primary comparison was fixed in advance. All other comparisons are secondary, and no correction for multiple comparisons was applied.
- The base-paper methods use the shared settings, which were tuned on Plain MAPPO. They were not tuned one by one, and their absolute success rates are far below those reported in the papers, whose settings are very different.
- RMAPPO did not learn under the shared settings and is reported only in @app:rmappo.
- The repeated experiments use the same ten training seeds in every setting, and the static target result is not explained.
- The study uses one simulated two-dimensional environment with point-mass drones, static obstacles, reliable observations and no communication delays. The number of target reassignments per episode, a secondary measure in the synopsis, was not measured.
