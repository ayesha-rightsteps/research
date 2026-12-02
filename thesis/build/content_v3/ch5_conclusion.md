# Conclusion {#ch:conclusion}

## Summary {#sec:summary5}

This thesis set out to build one multi-agent reinforcement learning policy that assigns moving targets to UAVs and keeps them safe at the same time, and to replace the usual fixed balance between mission and safety with a weight that depends on the situation. The framework combines MAPPO with a Hungarian assignment that is solved at every step, a conflict graph that tells each drone which neighbours are on a collision course, a 24-ray range sensor for obstacles and a critic with separate mission and safety value heads. A small Priority Arbitration Head sets the weight between the two advantages from the hazard time, the distance to the target and the number of conflicts.

The work did not follow a straight line. A first version, close to the synopsis, gave the same result whatever weight was used. Diagnostic checks traced this to the environment and the critic: the drones collided mostly with obstacles that the PAH could not see, and with a single critic the two advantages were almost the same signal. A redesign removed these causes. A second finding concerned the PAH itself: a weight trained through the policy gradient is pushed towards the mission when danger is highest, because its gradient is the difference between the mission and safety advantages. The final PAH learns the risk of a safety cost by regression and sets the weight from it.

## Conclusions {#sec:conclusions}

The objectives of the synopsis were met as follows.

1. **Design of the PAH in a unified framework.** The framework was implemented and trained end to end; 186 models were trained and tested under one protocol. The learned weight follows danger as intended: about 0.13 to 0.19 when a collision is imminent and about 0.8 when nothing is ahead, and it turns towards safety earlier than a hand-coded rule.
2. **Different numbers of drones.** Success falls as the number of drones grows, for every method. From three to ten drones the proposed framework lost 10.0 points, against 17.4 for the fixed weight and 44.8 for the IGAT-style method.
3. **Controlled comparisons.** With eight drones, the learned weight improved mission success over a fixed weight by 8.6 points (95% interval 1.7 to 15.4), the conflict graph observation contributed about 15 points and the separate safety head about 30 points, and removing the assignment mechanism cost 14.3 points. With five drones, the learned weight was not clearly better than a hand-coded rule.

MAPPO with PAH ranked first among nine methods at both difficulty levels, with 86.8% success with five drones and 82.7% with eight, and its lead over the fixed weight held in all 31 test settings taken from the base papers' experiments. The thesis therefore supports its central claim, with a modest effect: a learned, risk-based balance between mission and safety is a useful part of a unified assignment and collision avoidance policy. It also shows that how the weight is learned matters as much as whether it is learned.

## Future Work {#sec:future}

Several directions follow from the results and their limits.

- **Replication on fresh seeds.** The primary comparison should be repeated on ten new seeds with no change to the design, reported separately, to narrow its wide interval.
- **Understanding the mechanism.** The states in which the learned weight differs most from a fixed one could be studied in detail to explain where the gain comes from, since the advantage check did not explain it.
- **Using the risk at execution time.** The PAH is currently used only during training. Giving the predicted risk to the actor as an input, or using it to switch between behaviours in flight, may let the policy act on it directly.
- **Richer settings.** Three-dimensional flight, moving obstacles, wind, heterogeneous drones and communication delays would bring the study closer to real missions, and a test on real hardware would show whether the policy transfers.
- **Base-paper methods with their own settings.** RMAPPO with its original batch setting and the IGAT-style method with its original width and dropout would answer the question of whether these baselines were disadvantaged by the shared settings.
- **The missing measure.** The number of target reassignments per episode, a secondary measure of the synopsis, should be added to the evaluation.
