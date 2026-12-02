# Conclusion and Future Work {#ch:conclusion}

This chapter concludes the thesis. It summarizes the research, states the conclusions with respect to the objectives and research questions of @ch:intro, restates the contributions, discusses the practical implications and the limitations, and outlines directions for future work.

## Summary of the Research {#sec:summary5}

This thesis set out to develop one multi-agent reinforcement learning policy that performs dynamic target assignment and collision avoidance for UAV swarms at the same time, and to replace the usual fixed reward coefficients between the mission and safety objectives with a state-dependent arbitration weight. The proposed framework combines MAPPO with a Hungarian target assignment that is solved at every decision step, a dynamic conflict graph that informs each UAV of the neighbours on a collision course, a 24-beam LiDAR for obstacle sensing and a centralized critic with separate mission and safety value heads. A lightweight Priority Arbitration Head determines the arbitration weight between the two advantages from the time-to-collision, the distance to the assigned target and the conflict neighbourhood count.

The research did not follow a straight path. A preliminary framework, close to the synopsis, produced the same mission success rate regardless of how the arbitration weight was chosen. A diagnostic analysis traced this result to the environment and the critic: the UAVs collided mostly with obstacles that the PAH could not perceive, and with a single critic the two advantages were almost identical. A redesign removed these causes. A second finding concerned the PAH itself: an arbitration weight trained through the policy gradient is pushed towards the mission objective when the danger is highest, because its gradient equals the difference between the mission and safety advantages. The final PAH therefore learns the risk of a safety cost by regression and derives the arbitration weight from that risk.

Nine methods were trained with ten random seeds at two difficulty stages under one controlled protocol, 186 models in total, and every model was evaluated on the same 200 evaluation episodes. The trained models were further evaluated under the experimental conditions of the two base papers without retraining.

## Conclusions {#sec:conclusions}

### Conclusions with Respect to the Objectives

The three objectives of the synopsis were achieved as follows.

1. **Design and implementation of the PAH within a unified framework.** The framework was implemented and trained end to end, with Hungarian target assignment and conflict graph information in a unified observation in a two-dimensional environment. The learned arbitration weight follows the danger as intended: about 0.13 to 0.19 when a collision is imminent and about 0.8 when no collision is predicted, and it shifts towards the safety objective earlier than a hand-coded rule.
2. **Evaluation with different numbers of UAVs.** The mission success rate decreases as the number of UAVs increases, for every method. From three to ten UAVs, the proposed framework declined by 10.0 percentage points, against 17.4 for the fixed weight and 44.8 for the IGAT-style method, so its performance deteriorates the least.
3. **Controlled ablation experiments.** With eight UAVs, the learned arbitration weight improved the mission success rate over the fixed-coefficient baseline by 8.6 percentage points (95% confidence interval 1.7 to 15.4); the conflict graph observation contributed 15.4 percentage points and the separate safety value head 30.0 percentage points, and removing the Hungarian assignment reduced the mission success rate by 14.3 percentage points. With five UAVs, the learned weight was not significantly better than the hand-coded rule.

### Conclusions with Respect to the Research Questions

The primary hypothesis H1 was accepted: with eight UAVs, the learned arbitration weight achieves a higher mission success rate than a fixed weight of 0.5. The learned weight is better than a hand-coded time-to-collision rule with eight UAVs but not with five (H2 partially supported). All examined components contribute to mission success in the more demanding setting (H3). MAPPO with the PAH ranked first among nine methods at both stages, with 86.8% mission success with five UAVs and 82.7% with eight, and its improvement over the fixed weight was statistically significant in all 31 generalization conditions taken from the base papers (H4).

The thesis therefore supports its central claim, with a modest effect size: a learned, risk-based balance between the mission and safety objectives is a useful component of a unified target assignment and collision avoidance policy. It also shows that the way in which the arbitration weight is learned matters as much as whether it is learned.

## Contributions {#sec:contrib5}

The contributions of this thesis can be summarized as follows.

- A unified MAPPO framework for joint dynamic target assignment and collision avoidance in which the observation of each UAV encodes its current Hungarian assignment, its conflict graph neighbourhood and its LiDAR readings, and in which the centralized critic has separate mission and safety value heads.
- The Priority Arbitration Head, which learns the risk of a safety cost from experience and converts it into a state-dependent arbitration weight, improving the mission success rate over a fixed weight with eight UAVs.
- The analytical result that an arbitration weight learned through the policy gradient is biased against safety, with a derivation of the cause.
- A controlled comparison with the methods of the base papers in one environment and a repetition of the base-paper experiments on obstacle density, swarm size, static targets, assignment frequency, loss of separation, sensor noise and decision time.

## Practical Implications {#sec:implications}

Three practical implications follow from the results. First, the proposed framework requires only the trained actor at execution time: the critic and the PAH are used only during training, so the decision time for the whole swarm is about 0.05 milliseconds per step on a laptop processor thread, the same as for the fixed-weight baseline and about six times less than for the graph attention method. Second, because the actor's input size does not depend on the number of UAVs, a model trained with one swarm size can be deployed with another, with a moderate loss of performance. Third, the results show that the information given to each UAV, in particular the conflict graph and the separation of mission and safety value estimates, has a larger effect than the arbitration weight alone; a practitioner should therefore invest first in the observation and the critic design and then in the arbitration of objectives.

## Limitations {#sec:limitations5}

The conclusions are subject to the limitations discussed in @sec:validity. The confidence interval of the primary result is wide, and the comparison has not been replicated on fresh seeds. The base-paper methods were trained with shared hyperparameters rather than individually tuned ones. The environment is two-dimensional, with point-mass UAVs and static obstacles, and the number of target reassignments per episode, a secondary measure of the synopsis, was not recorded. The mechanism through which the PAH improves mission success is not fully explained.

## Future Work {#sec:future}

Several directions for future work follow from the results and their limitations.

- **Replication on fresh seeds.** The primary comparison should be repeated with ten new seeds and no change to the design, and reported separately, in order to narrow its wide confidence interval.
- **Analysis of the mechanism.** The states in which the learned arbitration weight differs most from the fixed weight could be studied in detail to explain where the improvement comes from, since the analysis of the learning signal did not explain it.
- **Using the predicted risk during execution.** The PAH is currently used only during training. Providing the predicted risk to the actor as an input, or using it to switch between behaviours during flight, may allow the policy to act on it directly.
- **More realistic environments.** Three-dimensional flight dynamics, moving obstacles, wind, heterogeneous UAVs and communication delays would bring the study closer to real missions, for example in a physics simulator such as PyBullet or Gazebo, and a hardware experiment would show whether the learned policy transfers to real UAVs.
- **Curriculum learning.** The four-stage curriculum of the synopsis was not used in the final experiments, so that every method received identical training. Whether a curriculum from three to eight UAVs improves the final performance of all methods equally remains open [@bengio2009; @narvekar2020].
- **Base-paper methods with their original settings.** RMAPPO with its original batch configuration and the IGAT-style method with its original width and dropout would answer whether these baselines were disadvantaged by the shared hyperparameters.
- **Additional evaluation measures.** The number of target reassignments per episode, a secondary measure of the synopsis, should be added to the evaluation.

## Concluding Remarks {#sec:remarks}

Multi-UAV coordination requires a balance between reaching targets and avoiding collisions, and this balance changes from one moment to the next. This thesis has shown that the balance can be learned as a function of the situation, that learning it through the policy gradient introduces a bias against safety, and that learning it from the observed collision risk avoids this bias and improves mission success in a controlled comparison. The effect is modest but consistent across the tested conditions, and it complements the larger contributions of the conflict graph and the separate safety value estimate.
