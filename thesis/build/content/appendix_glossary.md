#A Glossary of Technical Terms {#app:glossary}

This appendix defines the technical terms used in this thesis, in alphabetical order. Where a term has a symbol, the symbol is given in parentheses.

Table: Glossary of technical terms {#tab:glossary w=1.8,4.0}
| Term | Definition |
|---|---|
| Ablation study | An experiment that removes or replaces one component of a method while keeping everything else fixed, in order to measure the contribution of that component |
| Actor | The policy network that maps the observation of a UAV to a distribution over velocity commands; in this thesis one actor is shared by all UAVs |
| Advantage ($A$) | The difference between the value of taking an action in a state and the average value of the state under the current policy; it indicates whether an action was better or worse than expected |
| Arbitrated advantage ($\tilde{A}$) | The weighted combination $\alpha z(\hat{A}^{m}) + (1 - \alpha) z(\hat{A}^{s})$ of the normalized mission and safety advantages that is used to update the actor |
| Arbitration weight ($\alpha$) | The state-dependent weight between 0.1 and 0.9 that determines how strongly the mission advantage, rather than the safety advantage, enters the actor update |
| Centralized critic | A value network that receives the observations of all UAVs during training; it is not needed during execution |
| Centralized training with decentralized execution (CTDE) | A multi-agent learning paradigm in which global information is used during training, while each agent acts on its own observation during execution |
| Collision distance ($R_{\text{col}}$) | The distance of 3 m below which two UAVs, or a UAV and an obstacle surface, are considered to have collided |
| Conflict graph | A graph rebuilt at every decision step whose edges connect pairs of UAVs predicted to come closer than the danger threshold within the look-ahead horizon |
| Conflict neighbourhood count ($n_{\text{conflict}}$) | The number of conflict graph edges of a UAV; one of the three inputs of the PAH |
| Confidence interval (CI) | An interval that contains the true value of a quantity with a stated probability, here 95%; a difference is statistically significant when its interval excludes zero |
| Danger zone | The region within 20 m of another UAV or an obstacle surface in which the safety reward is negative |
| Decentralized partially observable Markov decision process (Dec-POMDP) | The formal model of cooperative multi-agent decision making in which each agent receives only a local observation |
| Decision step | One step of the simulation, in which every UAV receives an observation and applies a velocity command |
| Distance at the closest point of approach (DCPA, $d^{*}$) | The predicted minimum distance between two UAVs if both keep their current velocities, restricted to the look-ahead horizon |
| Distance to the assigned target ($d_{\text{target}}$) | The Euclidean distance between a UAV and its currently assigned target; one of the three inputs of the PAH |
| Generalized advantage estimation (GAE) | A method that estimates the advantage as an exponentially weighted sum of temporal difference errors, controlled by the parameter $\lambda$ |
| Hungarian algorithm | An exact polynomial-time algorithm for the linear assignment problem; here it assigns targets to UAVs so that the total UAV-target distance is minimal |
| LiDAR | A range sensor; in this thesis 24 beams, 15° apart and with a range of 100 m, return the distance to the nearest obstacle surface or boundary |
| Loss of separation (LoS) | The number of UAV pairs closer than three collision distances (9 m), summed over the steps of an episode |
| Mission reward ($r^{m}$) | The reward component for the target assignment objective: progress towards the assigned target, a distance penalty and a team bonus |
| Mission success rate (MSR) | The percentage of episodes in which all UAVs reach their assigned targets without any collision within 500 decision steps |
| Percentage point (pp) | The unit of a difference between two percentages, for example a change from 40% to 50% is an increase of 10 pp |
| Priority Arbitration Head (PAH) | The lightweight feedforward network that predicts the risk of a safety cost from $\tau_{\text{collision}}$, $d_{\text{target}}$ and $n_{\text{conflict}}$ and converts it into the arbitration weight $\alpha$ |
| Proximal Policy Optimization (PPO) | A policy gradient method that limits each policy update with a clipped surrogate objective |
| Real-time reassignment | Solving the target assignment again at every decision step, so that a UAV may switch to a different target when the targets move |
| Safety reward ($r^{s}$) | The reward component for the collision avoidance objective: zero in open airspace, negative inside the danger zone and $-10$ at a collision |
| Time to the closest point of approach (TCPA, $t^{*}$) | The predicted time until two UAVs reach their minimum distance if both keep their current velocities |
| Time-to-collision ($\tau_{\text{collision}}$) | The predicted number of decision steps until a UAV collides with another UAV or an obstacle, capped at the horizon of 3 steps; one of the three inputs of the PAH |
| Two-head critic | A centralized critic with two output heads that estimate the mission value $V^{m}$ and the safety value $V^{s}$ separately |
| Welch confidence interval | A confidence interval for the difference of two means that does not assume equal variances |
