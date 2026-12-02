# Results and Discussion {#ch:results}

This chapter presents and discusses the results in the order in which they answer the research questions. @sec:prelim summarizes the preliminary framework and the diagnostic analysis that led to the final design, and @sec:bias derives why the initial Priority Arbitration Head was biased against safety. @sec:main reports the main comparison of all methods, including the secondary measures of the synopsis, and @sec:primary tests the primary hypothesis. @sec:components presents the ablation results, and @sec:alpha analyses how the learned arbitration weight behaves. @sec:vsbase compares the results with the DA-MAPPO paper, and @sec:experiments reports the generalization experiments taken from the base papers. The chapter closes with a summary of the hypothesis tests, a discussion of the findings and an analysis of the threats to validity.

Unless stated otherwise, all results in @sec:main to @sec:experiments come from the final evaluation protocol of @sec:evaluation: 200 deterministic evaluation episodes per model with evaluation seed 7001, ten training seeds per method and stage, means with 95% confidence intervals, and differences between methods with 95% Welch confidence intervals. Differences in mission success rate are reported in percentage points (pp).

## Preliminary Study and Diagnostic Analysis {#sec:prelim}

### Results of the Preliminary Framework

The preliminary framework followed the synopsis closely. Obstacles were points rather than circles, each UAV sensed obstacles through four proximity readings along the cardinal directions, the time-to-collision used by the PAH was computed only from the conflict graph between UAVs, and a single centralized critic estimated the value of the combined reward. The PAH of this version added a small learned correction to a time-based formula and was trained jointly with the actor through the policy gradient.

Three ways of choosing the arbitration weight were trained with this framework: a fixed weight of 0.5, the hand-coded τ-rule and the learned PAH. @fig:v3 shows the results. With five UAVs and five seeds the three methods reached mission success rates of 89.2%, 87.5% and 89.5%, and with eight UAVs and one seed 73.5% and 72.0%. The choice of arbitration weight therefore changed the mission success rate by at most two percentage points. Removing the assignment mechanism, in contrast, reduced the mission success rate with eight UAVs from 72.0% to 51.5%.

![Mission success rates of the preliminary framework](v3_alpha_tie.png){#fig:v3 w=5.6}

### Diagnostic Analysis

Rather than tuning the arbitration weight further, a set of diagnostic checks was run on the trained models without any additional training. The checks produced four findings, summarized in @tab:diag.

Table: Findings of the diagnostic analysis of the preliminary framework {#tab:diag w=2.4,3.4}
| Diagnostic question | Finding |
|---|---|
| With what did the UAVs collide? | 94% to 100% of the collisions of the three main methods were with obstacles, not with other UAVs |
| What could the PAH perceive? | Its time-to-collision was computed only from the conflict graph between UAVs, so it could not perceive the main source of danger |
| How often was the safety reward active? | On 0.2% to 1.7% of UAV steps during training; the conflict graph reported a conflict on at most 0.4% |
| Did the arbitration weight change the learning signal? | The arbitrated advantage correlated 0.95 to 1.00 with the combined advantage for every method |

The last finding was confirmed directly. When the arbitration was removed altogether, so that the actor learned from the combined advantage alone, the mission success rate with five UAVs did not decrease: Plain MAPPO reached 89.9% and the fixed weight 88.2% with the same five seeds on the same hardware.

The diagnostic analysis led to one conclusion: the preliminary framework gave the arbitration weight nothing to decide. The danger came from obstacles that the PAH could not perceive, the obstacle sensing was coarse, and with one critic the two advantages were nearly the same signal. The final framework changed exactly these points. Obstacles became circles with a radius of 12 m, the four proximity readings were replaced by a 24-beam LiDAR, the time-to-collision was extended to obstacles, and the critic received a separate safety value head (@ch:methods).

### Solvability Check

Before the final methods were trained, the redesigned task was checked to be solvable. A hand-written rule that steers away from the nearest obstacle detected by the LiDAR reached a mission success rate of 82% without any obstacle collision in a dense five-UAV setting. Plain MAPPO clearly outperformed a policy that flies straight to the target: 61.5% to 71% against 36.5% with five UAVs, and 42% to 53.5% against 10% with eight UAVs, on the tuning seeds. The remaining failures of the learning methods are therefore failures of learning, not of the environment.

## Bias of the Initial Priority Arbitration Head {#sec:bias}

### Empirical Observation

After the final environment and critic were in place, the initial PAH design was trained again with ten seeds. Its first completed run, at Stage 3, performed poorly in the training-time evaluations: 56.0% mission success against 86.5% for the hand-coded τ-rule with the same seed. This is a single seed evaluated during training, and it is reported only to show the size of the problem. To determine what the PAH had learned, its final model was evaluated for 100 episodes and its learned correction was recorded in every state. When a collision was less than one step away ($\tau_{\text{collision}} < 1$, 134 states), the correction was $+0.200$, the largest value permitted by the design. It was $+0.198$ for $1 \le \tau_{\text{collision}} < 3$ and $-0.080$ when no collision was predicted. The PAH therefore increased the weight of the mission objective precisely when the danger was highest.

### Analytical Explanation

The reason follows from the actor objective. With the arbitrated advantage of @eq:mixed, the derivative of the advantage with respect to the arbitration weight is

$$ \frac{\partial \tilde{A}_{i,t}}{\partial \alpha_{i,t}} = z(\hat{A}^{m}_{i,t}) - z(\hat{A}^{s}_{i,t}) $$ {#eq:biasgrad}

When the PAH is trained through the policy gradient, its parameters move $\alpha$ in the direction that increases the surrogate objective, which in effect means towards whichever normalized advantage is larger. In dangerous states the safety advantage is strongly negative, because a collision may follow, so the mission advantage is the larger one and the gradient increases $\alpha$. The more dangerous the state, the stronger this effect. An arbitration weight that is learned through the policy objective is therefore biased against safety by construction, independently of the network architecture. The same effect was present in the preliminary framework, where it was weaker because the safety advantage was hardly distinct from the mission advantage; the two value heads made it visible.

### Consequence for the Final Design

This analysis is the reason for the one change to the PAH compared with the synopsis. The final PAH keeps the same three inputs and the same lightweight network, but it predicts the risk of a safety cost and learns it by regression on the observed safety returns, with no gradient from the actor loss (@sec:pah). The change was made once, on the basis of @eq:biasgrad, and was checked only on synthetic data and a short 300-episode trial run before all final runs were trained. The initial design is reported as a documented finding, and its runs are stored with the other results.

## Comparison of All Methods {#sec:main}

### Mission Success, Collision and Timeout Rates

@tab:main and @fig:main report the mission success, collision and timeout rates of all nine methods at both stages. MAPPO + PAH achieved the highest mission success rate at both stages, 86.8% with five UAVs and 82.7% with eight UAVs, and also the lowest collision rate. Timeouts were rare for every method except IPPO, so almost every failure was a collision.

Table: Mission success, collision and timeout rates (%), mean over 10 seeds with the 95% half-width for mission success {#tab:main w=2.0,1.1,0.75,1.0,1.1,0.75,1.0}
| Method | S2 success | S2 collision | S2 timeout | S3 success | S3 collision | S3 timeout |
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
Note: S2 = Stage 2 (5 UAVs, 10 obstacles); S3 = Stage 3 (8 UAVs, 20 obstacles). RMAPPO is not included because it did not learn under the shared hyperparameters (@app:rmappo).

![Mission success rate of all methods at Stage 2 and Stage 3](main_fig1_success_all_methods.png){#fig:main w=5.77}

The four base-paper methods all performed clearly below the proposed framework. Their order, with the IGAT-style method first, DA-MAPPO (2D) second and MAPPO and IPPO last, already indicates the value of two components of the framework: the conflict graph, which only the IGAT-style method uses, and real-time reassignment, which DA-MAPPO (2D) has and MAPPO and IPPO lack. All methods performed worse at Stage 3 than at Stage 2, but the decrease differed widely: 4.1 pp for MAPPO + PAH against 24.7 pp for Plain MAPPO and 40.4 pp for IPPO. The methods with the conflict graph observation and two value heads were therefore much less sensitive to the larger swarm and the higher obstacle density.

### Secondary Measures

The synopsis specified four secondary measures: the inter-UAV collision count, the obstacle collision count, the number of target reassignments per episode and the average trajectory length per UAV. @tab:time reports the measures that were recorded, together with the average completion time $T_{\text{ave}}$ of DA-MAPPO. The number of target reassignments was not recorded (@sec:validity).

Table: Average completion time, average trajectory length per UAV and collision counts {#tab:time w=2.3,0.7,0.7,1.1,0.7,0.7,1.1}
| Method | S2 T_ave | S2 L_ave | S2 collisions UAV, obstacle | S3 T_ave | S3 L_ave | S3 collisions UAV, obstacle |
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
Note: T_ave in decision steps and L_ave in metres, both on successful episodes only. Collision counts: inter-UAV and UAV-obstacle collisions over all 2,000 evaluation episodes of a method (10 seeds × 200 episodes).

Three observations follow from @tab:time. First, MAPPO + PAH also completed the mission fastest at Stage 3, in 61 decision steps on average against 76 for the fixed weight, so its higher success rate was not obtained by slower, more cautious flight. Second, without any assignment mechanism the trajectory of a successful episode was about twice as long (342 m against 173 m at Stage 3), because the UAVs kept pursuing targets that had moved far away instead of switching to closer ones; the same variant also had the largest number of inter-UAV collisions among the ablation methods (127 at Stage 3), because UAVs crossed each other's paths more often. Third, UAV-obstacle collisions outnumbered inter-UAV collisions for every method by an order of magnitude, which confirms that obstacles remained the main difficulty after the redesign. Because $T_{\text{ave}}$ and $L_{\text{ave}}$ are computed on successful episodes only, they rest on few episodes for methods with low success rates and should be read as descriptive.

@fig:outcomes shows how the Stage 3 evaluation episodes ended. For every method most failures were UAV-obstacle collisions, and MAPPO + PAH had the fewest of them.

![Outcomes of the Stage 3 evaluation episodes](main_fig4_outcomes.png){#fig:outcomes w=5.5}

## Test of the Primary Hypothesis {#sec:primary}

### Primary Result

The primary hypothesis H1 stated that, with eight UAVs, MAPPO + PAH achieves a higher mission success rate than Fixed-weight MAPPO. The difference was **+8.6 percentage points, with a 95% confidence interval from +1.7 to +15.4**. The entire interval lies above zero, so by the decision rule fixed before training, H1 is accepted. MAPPO + PAH was higher than the fixed weight for 9 of the 10 seed indices. The interval is wide and its lower bound is small: the data support an improvement somewhere between about 2 and 15 percentage points, not a precise improvement of 8.6 percentage points.

### Secondary Comparisons

@fig:forest and @tab:secondary give the difference between MAPPO + PAH and every other method. These comparisons are secondary and were not corrected for multiple comparisons. With five UAVs the improvement over the fixed weight was similar, +7.0 pp [+2.8, +11.1]. The learned arbitration weight clearly outperformed the hand-coded τ-rule with eight UAVs, +11.3 pp [+4.6, +17.9], but not with five UAVs, where the difference of +2.0 pp has a confidence interval from −2.6 to +6.6 and is not statistically significant. The same holds for the variant without assignment at Stage 2 (+3.4 pp [−1.8, +8.5]).

![Difference in mission success between MAPPO + PAH and each method](main_fig2_pah_vs_each_method.png){#fig:forest w=5.77}

Table: MAPPO + PAH minus each method, mission success in percentage points with 95% Welch confidence intervals {#tab:secondary w=2.4,1.9,1.9}
| Compared with | Stage 2 | Stage 3 |
|---|---|---|
| Fixed-weight MAPPO | +7.0 [+2.8, +11.1] | **+8.6 [+1.7, +15.4] (primary)** |
| Hand-coded τ-rule MAPPO | +2.0 [−2.6, +6.6], not significant | +11.3 [+4.6, +17.9] |
| MAPPO + PAH (no assignment) | +3.4 [−1.8, +8.5], not significant | +14.3 [+6.3, +22.3] |
| Plain MAPPO | +17.9 [+13.0, +22.8] | +38.5 [+32.8, +44.2] |
| IGAT-style MAPPO | +13.9 [+7.7, +20.0] | +36.0 [+26.0, +45.9] |
| DA-MAPPO (2D) | +26.9 [+22.6, +31.2] | +53.9 [+49.3, +58.4] |
| MAPPO | +31.1 [+25.8, +36.3] | +60.8 [+55.5, +66.1] |
| IPPO | +29.4 [+21.4, +37.3] | +65.6 [+59.6, +71.6] |

### Sensitivity to the Seed Used During Development

Because the bias of the initial PAH was observed on seed 42, it could be asked whether the final design was shaped by that seed. @tab:seed42 repeats the main comparisons without seed 42. The results change only slightly. On seed 42 itself, the final PAH reached 79.5% at Stage 3, slightly below the hand-coded τ-rule with 82.0%, so the design was not tuned to perform well on that seed.

Table: Main comparisons with and without seed 42 {#tab:seed42 w=2.8,1.6,1.6}
| Comparison | Seeds 42 to 51 | Seeds 43 to 51 |
|---|---|---|
| Stage 3, MAPPO + PAH minus Fixed-weight MAPPO | +8.6 [+1.7, +15.4] | +7.9 [+0.7, +15.1] |
| Stage 3, MAPPO + PAH minus Hand-coded τ-rule MAPPO | +11.3 [+4.6, +17.9] | +12.8 [+5.9, +19.6] |
| Stage 2, MAPPO + PAH minus Fixed-weight MAPPO | +7.0 [+2.8, +11.1] | +7.7 [+3.1, +12.2] |

## Ablation Study: Contribution of Each Component {#sec:components}

### Controlled Decomposition of the Performance Gap

The difference between MAPPO + PAH and DA-MAPPO (2D) at Stage 3 is large, 53.9 pp, but most of it does not come from the PAH. Because the methods differ from each other in one component at a time, the gap can be decomposed into controlled steps, shown in @fig:gap and @tab:gap. Replacing the relative positions of all teammates with the conflict graph features contributed +15.4 pp; adding the separate safety value head and the arbitrated advantage with a fixed weight contributed +30.0 pp; and replacing the fixed weight with the PAH contributed the final +8.6 pp. The steps are only approximately additive, because the components may interact. The contribution of the PAH itself is therefore the primary +8.6 pp, not the whole gap.

![Contribution of each component from DA-MAPPO (2D) to MAPPO + PAH](main_fig3_gap_breakdown.png){#fig:gap w=5.77}

Table: Controlled steps from DA-MAPPO (2D) to MAPPO + PAH, mission success in percentage points {#tab:gap w=2.0,2.0,1.4,1.4}
| Component added | From and to | Stage 2 | Stage 3 |
|---|---|---|---|
| Conflict graph observation | DA-MAPPO (2D) to Plain MAPPO | +9.0 [+5.0, +13.0] | +15.4 [+10.3, +20.4] |
| Two value heads | Plain MAPPO to Fixed-weight MAPPO | +11.0 [+7.0, +14.9] | +30.0 [+22.8, +37.1] |
| Learned arbitration weight (PAH) | Fixed-weight MAPPO to MAPPO + PAH | +7.0 [+2.8, +11.1] | +8.6 [+1.7, +15.4] |

### Contribution of the Hungarian Assignment

The contribution of the assignment mechanism was measured in two ways. Removing it completely from MAPPO + PAH, so that UAV $i$ always pursues target $i$, reduced the mission success rate by 14.3 pp at Stage 3 [+6.3, +22.3], but by only 3.4 pp at Stage 2, which is not statistically significant. Comparing real-time reassignment with an assignment fixed at the start, using the base-paper agent (DA-MAPPO (2D) minus MAPPO), gave +7.0 pp [+2.3, +11.6] at Stage 3 and +4.2 pp [−0.4, +8.7], not significant, at Stage 2. Real-time reassignment therefore improves mission success, and its effect is larger when there are more UAVs and more targets to exchange.

### Summary of the Ablation Results

The ablation results show that each of the three components named in the third objective of the synopsis contributes to mission success at Stage 3: the conflict graph (+15.4 pp), the Hungarian assignment (+14.3 pp when removed from the full framework) and the learned arbitration weight (+8.6 pp). The separate safety value head, which was added during the redesign, has the largest single effect (+30.0 pp). At Stage 2 the effects of the assignment and of learning the weight instead of using the hand-coded rule are smaller and not statistically significant, which indicates that these components matter most in the more demanding setting.

## Behaviour of the Learned Arbitration Weight {#sec:alpha}

### Arbitration Weight as a Function of Time-to-Collision

@fig:alpha shows the arbitration weight used by each method, grouped by the time-to-collision of the state. The learned weight follows the danger: it was about 0.13 (Stage 2) and 0.19 (Stage 3) when a collision was less than one step away, and about 0.85 and 0.81 when no collision was predicted. Between these extremes, at one to two steps from a collision, the PAH already used 0.25 and 0.32, while the hand-coded rule still used 0.51. The learned weight therefore shifts towards the safety objective earlier than the formula, which is plausible given what it learns: the observed safety cost often follows a situation by more than one step. Most danger signals came from obstacles, 89% at Stage 2 and 80% at Stage 3, which confirms that extending the time-to-collision to obstacles was necessary.

![Arbitration weight α against time-to-collision](p1b_fig3_alpha_by_tau.png){#fig:alpha w=5.77}

### Effect on the Learning Signal

A further analysis examined whether the PAH works by changing the direction of the actor's learning signal. For 80 trained two-head models the advantages were recomputed on training-style batches. The mission and safety advantages were only weakly correlated (0.13 to 0.28), so the two heads carry different information. However, the arbitrated advantage of every method remained 92% to 99% correlated with the combined advantage, and the closeness of a method's signal to the combined one did not track its mission success. This analysis therefore does not explain the source of the improvement, and this thesis does not claim that the PAH works by reshaping the advantage. A plausible explanation, not tested here, is that the small part of the signal that the arbitration does change falls on the rare dangerous states that decide whether an episode ends in a collision.

### Learning Curves

The learning curves in @fig:curves show the same ranking of methods during training as in the final evaluation. They are based on the training-time evaluations (20 episodes every 100 training episodes, with a different evaluation seed), so their levels differ from the final results and they are shown only for their shape. MAPPO + PAH reached the highest level at both stages; at Stage 3 the IGAT-style method learned fastest at first but then declined, and the fixed weight was still improving at the end of training.

![Learning curves during training](main_fig5_learning_curves.png){#fig:curves w=5.77}

## Comparison with the DA-MAPPO Paper {#sec:vsbase}

The results reported in the DA-MAPPO paper [@sheng2026] cannot be compared directly with those of this thesis. That study used a three-dimensional simulator with three UAVs, 30 to 50 obstacles, a different sensor, a staged training procedure and about three million training steps; this thesis uses a two-dimensional environment, five or eight UAVs, 10 or 20 obstacles, no curriculum and 8,000 episodes. The two-dimensional DA-MAPPO of this thesis reached 28.9% at Stage 3, whereas the original DA-MAPPO reached 90% in its most difficult environment. The difference reflects the setting and the training budget, not the quality of either implementation.

What can be compared is the pattern. @fig:rank places the ranking of methods in the most difficult environment of the DA-MAPPO paper next to the ranking at Stage 3 of this thesis. In both studies dynamic assignment ranks above rigid assignment, IPPO is the weakest learning method and MAPPO lies between them. In the environment of this thesis, MAPPO + PAH ranks above all of the base-paper methods. A comparison that does not depend on the absolute level is the improvement over MAPPO, which is positive for DA-MAPPO in both studies.

![Ranking of methods in the DA-MAPPO paper and in this study](main_fig6_ranking_vs_paper.png){#fig:rank w=5.77}

## Generalization Experiments from the Base Papers {#sec:experiments}

### Experimental Design

The base papers evaluate their methods under several conditions. DA-MAPPO varies the obstacle density, uses static and dynamic targets and, in an ablation, updates the assignment only every 50 steps; IGAT-MARL varies the number of aircraft and reports the loss of separation and the number of active graph edges. These experiments were repeated on the trained models of this thesis without any retraining: the same 180 models (RMAPPO excluded) were evaluated on 200 episodes with one test condition changed at a time. Because the models were trained in one condition, every method is expected to perform worse in the others; the comparison between methods is what matters. This design also corresponds to Stage 4 of the synopsis, generalization to swarm sizes not seen during training. All results in this section are secondary. @tab:experiments summarizes them.

Table: Summary of the generalization experiments {#tab:experiments w=1.4,1.3,1.6,2.4}
| Experiment | Source | Condition changed at test time | Result |
|---|---|---|---|
| Obstacle density | DA-MAPPO | 10 to 50 obstacles | Every method declines; MAPPO + PAH is first at every density |
| Static targets | DA-MAPPO | Targets do not move | Every method declines; MAPPO + PAH declines least |
| Assignment every 50 steps | DA-MAPPO | Assignment updated every 50 steps | Small decline for every method, 0.7 to 3.8 pp |
| Swarm size | IGAT-MARL | 3 to 10 UAVs | MAPPO + PAH declines least |
| Loss of separation, active edges | IGAT-MARL | Measured in the trained condition | MAPPO + PAH not lower than the fixed weight |
| LiDAR noise | Added | Noise up to 10% of the beam range | At most about 3 pp lost |
| Decision time | Added | Time per decision step | PAH adds no cost; IGAT-style about six times slower |

### Obstacle Density

@fig:density shows the mission success rate when the number of obstacles changes from 10 to 50. Every method declined as obstacles were added. MAPPO + PAH ranked first at every density at both stages; at Stage 3 its mission success rate decreased from 93.5% with 10 obstacles through 82.7% with 20 and 70.3% with 30 to 51.3% with 40 and 40.4% with 50, while the methods without a conflict graph (DA-MAPPO (2D), MAPPO and IPPO) declined to about 2% to 3%. The methods ranked just below MAPPO + PAH changed places at some densities, but only where their confidence intervals overlap. The improvement of MAPPO + PAH over the fixed weight remained between +7.0 and +11.3 pp at Stage 2 and was statistically significant at every density.

![Mission success rate against obstacle density](p3_fig1_density.png){#fig:density w=5.77}

### Static Targets

In the DA-MAPPO paper static targets are the easier condition. In this thesis every method performed worse when the targets stopped moving, and the decrease was statistically significant for 17 of the 18 combinations of method and stage (@fig:static). MAPPO + PAH declined the least, 7.0 pp at Stage 3 against 15.0 pp for the fixed weight, so its improvement over the fixed weight increased to +16.6 pp [+7.8, +25.4]. The reason was not tested. A plausible explanation is that the policies, trained only with moving targets, learned to rely on the drift of the targets. The two studies also define dynamic targets differently: in DA-MAPPO targets exchange positions, whereas in this thesis they drift continuously. This result is therefore reported as an observation without a tested explanation.

![Mission success with moving and static targets](p3_fig3_static.png){#fig:static w=5.77}

### Assignment Every 50 Steps

When the assignment was updated only every 50 decision steps instead of at every step, every method that had been trained with real-time reassignment declined slightly, by 0.7 to 3.8 pp (@fig:assign50). The improvement of MAPPO + PAH over the fixed weight remained, +6.6 pp at Stage 2 and +7.7 pp at Stage 3. Real-time reassignment therefore helps, but in this environment its effect is modest and smaller than in the DA-MAPPO paper.

![Mission success with assignment every step and every 50 steps](p3_fig4_assign50.png){#fig:assign50 w=5.5}

### Swarm Size

The actor of the methods that use the conflict graph does not depend on the number of UAVs, so the same model can be evaluated with three to ten UAVs. @fig:swarm shows the results. MAPPO, DA-MAPPO (2D) and IPPO observe all teammates and cannot be evaluated with a different swarm size without retraining. From three to ten UAVs, the Stage 3 model of MAPPO + PAH declined by 10.0 pp (from 90.5% to 80.5%), the fixed weight by 17.4 pp and the IGAT-style method by 44.8 pp. The Stage 2 models, trained with five UAVs, showed the same order, with declines of 8.8 pp for MAPPO + PAH and 13.0 pp for the fixed weight. This answers the second objective of the synopsis: performance decreases as the number of simultaneous assignment and conflict interactions grows, and it decreases least for the proposed framework.

![Mission success rate against the number of UAVs](p3_fig5_swarm.png){#fig:swarm w=5.77}

### Loss of Separation and Active Edges

The loss of separation (LoS) of IGAT-MARL counts how often two UAVs come closer than three collision distances. @tab:los reports it together with the number of active conflict edges. MAPPO + PAH did not have fewer separation losses than the fixed weight or the hand-coded rule: at Stage 3 it had 0.63 per episode against 0.55 and 0.73. The IGAT-style method had considerably more, 2.64. Both measures increased with the number of UAVs for every method (@fig:los), as in the IGAT-MARL paper. The advantage of MAPPO + PAH therefore lies in mission success, not in keeping UAVs further apart, which is consistent with the finding that most failures were obstacle collisions.

Table: IGAT-MARL measures in the trained condition {#tab:los w=2.3,0.9,0.9,0.9,0.9}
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
Note: the values are descriptive; no confidence intervals were computed for them.

![Loss of separation against the number of UAVs](p3_fig6_swarm_los.png){#fig:los w=5.77}

### LiDAR Noise and Decision Time

Gaussian noise was added to every LiDAR reading, with a standard deviation of up to 10% of the beam range. No method lost more than about 3 pp; MAPPO + PAH decreased from 82.7% to 80.8% at Stage 3, and its improvement over the fixed weight remained between +8.5 and +8.7 pp (@fig:noise).

![Mission success rate against LiDAR noise](p3_fig7_noise.png){#fig:noise w=5.0}

The time needed to compute the actions of the whole swarm in one decision step was measured on one laptop processor thread (@fig:timing). MAPPO + PAH and the fixed weight required the same time, 0.04 to 0.05 milliseconds per step, because the PAH is not used during execution. The IGAT-style method, whose actor computes graph attention, required about six times longer. The environment step and the construction of the conflict graph are not included, and the absolute values depend on the machine.

![Decision time per step against the number of UAVs](p3_fig8_timing.png){#fig:timing w=5.0}

### Improvement over the Fixed Weight in All Conditions

@fig:lead collects the improvement of MAPPO + PAH over the fixed weight in all 31 test conditions of this section, 14 at Stage 2 and 17 at Stage 3, covering obstacle density, static targets, assignment every 50 steps, swarm size and LiDAR noise. The 95% confidence interval lies above zero in all 31 conditions. The improvement is smallest with three UAVs (+3.5 pp at Stage 2 and +4.8 pp at Stage 3), where few conflicts need to be resolved, and it tends to increase as the task becomes more demanding. These 31 results use the same ten training seeds, so they are not independent confirmations; they show that the improvement is not tied to one test condition.

![Improvement of MAPPO + PAH over Fixed-weight MAPPO in all test conditions](p3_fig2_pah_lead.png){#fig:lead w=5.77}

## Summary of the Hypothesis Tests {#sec:hypotheses}

@tab:hyptest summarizes the outcome of each hypothesis of @tab:rq.

Table: Outcome of the hypothesis tests {#tab:hyptest w=0.6,2.6,1.0,2.4}
| No. | Hypothesis | Outcome | Evidence |
|---|---|---|---|
| H1 | MAPPO + PAH achieves a higher mission success rate than Fixed-weight MAPPO at Stage 3 (primary) | Accepted | +8.6 pp [+1.7, +15.4] (@sec:primary) |
| H2 | MAPPO + PAH outperforms Hand-coded τ-rule MAPPO | Partially supported | Stage 3: +11.3 pp [+4.6, +17.9]; Stage 2: +2.0 pp, not significant |
| H3 | The conflict graph, the safety value head and the real-time assignment each contribute to mission success | Supported at Stage 3, partially at Stage 2 | +15.4, +30.0 and +14.3 pp at Stage 3; assignment not significant at Stage 2 (@sec:components) |
| H4 | The framework outperforms the base-paper methods and its advantage persists across conditions; performance decreases with swarm size | Supported | First among nine methods at both stages; improvement over the fixed weight significant in 31 of 31 conditions; decline of 10.0 pp from 3 to 10 UAVs (@sec:experiments) |

## Discussion {#sec:discussion}

### Answers to the Research Questions

The results answer the four research questions as follows. **RQ1:** with eight UAVs, MAPPO with a learned arbitration weight achieved a higher mission success rate than the same agent with a fixed weight, by 8.6 pp with a confidence interval from 1.7 to 15.4 pp. **RQ2:** the learned arbitration weight outperformed a hand-coded time-to-collision rule clearly with eight UAVs but not with five. **RQ3:** the conflict graph observation and the separate safety value head contributed more to the final mission success than the learned arbitration weight itself, and real-time assignment mattered most with many UAVs. **RQ4:** trained in the same environment, the base-paper methods all ranked below the proposed framework, in an order that agrees with the DA-MAPPO paper, and the improvement over the fixed weight persisted with denser obstacles, different swarm sizes, static targets, slower reassignment and LiDAR noise.

### How the Arbitration Weight Should Be Learned

The first point concerns how an objective weight should be learned. The obvious design, letting the weight follow the same policy gradient as the actor, does not work: @eq:biasgrad shows that the gradient pushes the weight towards the larger advantage, which in dangerous states is the mission advantage. The bias was hidden in the preliminary framework because the two advantages were almost the same signal, and it appeared as soon as the critic separated them. Learning the weight from a predicted risk, outside the policy objective, avoids the bias while keeping what the synopsis intended: a weight that depends on the situation and is learned from experience. This finding is relevant beyond UAV coordination, because any method that learns state-dependent objective weights through the policy objective is exposed to the same gradient.

### Size and Conditions of the Effect

The second point concerns the size of the effect. The PAH is a small part of the framework, and its contribution is modest compared with the conflict graph and the safety value head. This is consistent with the DA-MAPPO ablation, in which the information in the observation determined whether the task could be solved at all, and it means that the claim of this thesis rests on a combination of components, of which the learned arbitration weight is the last. The improvement provided by the learned weight increases with the difficulty of the task: it is smallest with three UAVs and larger with more UAVs and more obstacles, which supports the view that arbitration matters most when the mission and safety objectives disagree often.

### What the PAH Does Not Do

The third point concerns the limits of the mechanism. The PAH did not reduce the loss of separation between UAVs, and the analysis of the learning signal could not show how it changes the direction of learning. The PAH affects how the actor learns from rare dangerous states, and its effect appears in the mission success rate, mainly through fewer obstacle collisions. A more detailed analysis of the states in which the learned weight differs from the fixed weight would be needed to explain the mechanism fully.

### Relation to the Literature

The results are consistent with the literature in several respects. The ranking of the base-paper methods agrees with the DA-MAPPO paper [@sheng2026], and the increase of separation losses with the number of UAVs agrees with IGAT-MARL [@rezaee2026]. The strong effect of the separate safety value head is in line with multi-objective reinforcement learning, in which keeping the objectives separate gives more information than a scalarized reward [@roijers2013; @hayes2022]. The bias of the initial PAH illustrates a general caution for methods that learn objective weights: the signal used to learn the weight must be independent of the quantity that the weight controls. The results also confirm the value of controlled comparisons with several seeds [@henderson2018; @agarwal2021]: several differences that would appear meaningful with one seed, for example the difference between the learned and the hand-coded weight at Stage 2, are not statistically significant with ten.

## Threats to Validity {#sec:validity}

The results are subject to the following threats to validity, which should be considered when interpreting them.

### Statistical Conclusion Validity

The confidence interval of the primary result is wide, and its lower bound is +1.7 pp. The primary comparison has not yet been repeated on a fresh set of seeds. Only the primary comparison was registered in advance; all other comparisons are secondary, and no correction for multiple comparisons was applied. The 31 generalization conditions use the same ten training seeds and are therefore not independent.

### Internal Validity

All methods share one environment, one training budget and one set of hyperparameters, so differences cannot be attributed to the setting. However, the shared hyperparameters were tuned on Plain MAPPO, and the base-paper methods were not tuned individually. Their absolute success rates are far below those reported in the original papers, whose settings differ considerably, and RMAPPO did not learn under the shared hyperparameters (@app:rmappo). The comparison is therefore a comparison of coordination mechanisms under equal conditions, not of the best achievable performance of each method.

### Construct Validity

The mission success rate follows the definition of DA-MAPPO, and the loss of separation follows IGAT-MARL. The number of target reassignments per episode, a secondary measure of the synopsis, was not recorded. $T_{\text{ave}}$ and $L_{\text{ave}}$ are computed on successful episodes only and are therefore based on different episodes for different methods. The static target result has no tested explanation.

### External Validity

The study uses one simulated two-dimensional environment with point-mass UAVs, static circular obstacles, observations without delay and no communication between UAVs. The results may not transfer directly to three-dimensional flight dynamics, moving obstacles, wind, sensor latency or real hardware. The generalization experiments indicate robustness to obstacle density, swarm size and LiDAR noise within the simulated environment only.
