# Materials and Methods {#ch:methods}

This chapter describes how the research was carried out. It first states the problem as a multi-agent decision process and then describes the simulated environment, the information each drone observes, the rewards, the learning algorithm and the Priority Arbitration Head. It then lists the methods that were compared, explains the training and evaluation protocol, and ends with the points where the final work differs from the approved synopsis and the reasons for each difference.

## Research Design {#sec:design}

The research is quantitative and experimental. A two-dimensional multi-UAV environment was implemented in Python, and every method was trained in it from scratch and then tested on the same set of episodes. The main question, whether a learned mission and safety weight improves mission success over a fixed weight with eight drones, was written down before the final training runs together with the rule for reading the answer. All other comparisons are treated as secondary.

The work went through two versions of the environment and the agent. The first version, used for most of the early experiments, gave the same result for every way of choosing the weight. A set of diagnostic checks on those trained models showed why, and the final version was designed to remove the causes. This chapter describes the final version; the first version and the diagnostic checks are summarized in @sec:prelim, because they explain several design choices.

@fig:framework gives an overview of the framework. During execution each drone runs the same small actor network on its own observation. During training a centralized critic estimates two values, one for the mission and one for safety, and the PAH sets the weight with which the two corresponding advantages enter the actor update.

![Overview of the framework. The upper part runs at every step, both in flight and during training; the lower part is used only during training. The two learned parts that set behaviour, the shared actor and the PAH, are shaded blue.](framework.png){#fig:framework w=5.77}

## Problem Formulation {#sec:formulation}

The task is modelled as a decentralized partially observable Markov decision process [@oliehoek2016], written as the tuple

$$ \langle \mathcal{N}, S, \{A_i\}, P, \{O_i\}, r, \gamma \rangle $$ {#eq:decpomdp}

where $\mathcal{N} = \{1, \ldots, N\}$ is the set of drones, $S$ the state of the world (positions and velocities of all drones and targets, and the obstacle layout), $A_i$ the action set of drone $i$, $P$ the transition function, $O_i$ the observation of drone $i$, $r$ the reward and $\gamma$ the discount factor. Each drone has exactly one target, and the assignment of targets to drones may change during an episode.

An episode ends successfully when every drone is within the target radius of the target currently assigned to it and no collision has happened. It ends in failure at the first collision, either between two drones or between a drone and an obstacle, and it ends in a timeout after 500 steps. The success definition is the one used by DA-MAPPO [@sheng2026], "all UAVs reach their assigned targets", and it is the same function for every method and every assignment mode.

## Simulation Environment {#sec:env}

@fig:env shows one moment of a test episode in the eight-drone setting. The world is a square of 500 by 500 units, where one unit can be read as one metre. Drones are holonomic point masses without heading: the action of a drone is a velocity vector $(v_x, v_y)$ with each component limited to the range from $-5$ to $5$ units per step, and the new position is the old position plus this velocity, kept inside the square. Positions of drones and targets at the start of an episode are drawn uniformly at random with a minimum distance of 6 units between any two of them.

![One moment of a Stage 3 test episode, played by the trained MAPPO + PAH model of seed 42. (a) The whole world after 11 steps: the paths flown by the eight drones since the start, their moving targets with arrival zones, the 20 obstacle discs and the current Hungarian assignment. (b) Close view of drone 2: the 24 range sensor rays and the points where they hit a disc, the safety zone, the collision boundaries of the discs, the velocity of the drone and the direction to its target, with the three PAH inputs and the weight α that the PAH gives in this state.](env_scene.png){#fig:env w=5.77}

Obstacles are static discs of radius 12. They are placed by rejection sampling so that no two discs overlap and every disc stays at least 20 units away from every drone start and every target. Each target moves at a speed of one unit per step in a random initial direction and reflects off the walls and off the discs; the reflection distance from a disc is chosen so that a drone hovering on its target can never touch the disc.

A collision happens when the centres of two drones are closer than 3 units, or when a drone's centre is closer than 3 units to the surface of a disc. A drone has reached its target when it is within 25 units of it.

Two difficulty levels are used, following the stages of the synopsis. **Stage 2** has five drones and ten discs, and **Stage 3** has eight drones and twenty discs. Stage 1 of the synopsis, three drones with static targets, was used only in the first version of the environment and is not part of the final comparison. @tab:env lists all environment settings.

Table: Environment settings (identical for every method) {#tab:env w=2.6,1.6,1.6}
| Setting | Stage 2 | Stage 3 |
|---|---|---|
| Drones | 5 | 8 |
| Obstacle discs (radius 12) | 10 | 20 |
| World size (units) | 500 × 500 | 500 × 500 |
| Maximum speed per axis (units per step) | 5 | 5 |
| Target speed (units per step) | 1 | 1 |
| Collision distance | 3 | 3 |
| Target radius | 25 | 25 |
| Episode limit (steps) | 500 | 500 |
| Range sensor | 24 rays, range 100 | 24 rays, range 100 |

## Observation {#sec:obs}

Each drone receives a vector of 50 numbers, listed in @tab:obs. All parts are scaled to roughly the range from $-1$ to $1$ so that the network sees inputs of similar size.

Table: The observation of one drone {#tab:obs w=2.8,0.7,2.2}
| Part | Size | Scaling |
|---|---|---|
| Own position | 2 | divided by 500 |
| Own velocity | 2 | divided by 5 |
| Offset to the assigned target | 2 | divided by 500 |
| Range sensor: distance to the nearest disc surface or wall along 24 directions, 15 degrees apart | 24 | divided by 100 |
| Four conflict neighbour slots, each with relative position, relative velocity and a flag that the slot is in use | 20 | position by 500, velocity by 5 |

The range sensor plays the role of the LiDAR in DA-MAPPO [@sheng2026]. Each ray returns the distance to the first disc surface or wall it meets, up to 100 units. The rays are fixed in the world frame because the drones have no heading.

### Target Assignment

At the start of every episode and again after every step, targets are assigned to drones by solving a linear assignment problem with the Hungarian method [@kuhn1955; @munkres1957],

$$ \sigma_t = \text{argmin}_{\sigma} \sum_{i=1}^{N} {\lVert p_i(t) - g_{\sigma(i)}(t) \rVert} $$ {#eq:hungarian}

where $p_i$ is the position of drone $i$, $g_k$ the position of target $k$, and $\sigma$ ranges over all one to one pairings. The implementation uses the solver in SciPy. Because the solution is recomputed at every step, a drone may change its target when the targets move; this is the real-time assignment of DA-MAPPO. The comparison methods also use three other modes: assignment solved once at the start and then kept ("fixed at reset", the rigid assignment of the base paper's baselines), no assignment mechanism at all, where drone $i$ simply follows target $i$ ("no assignment"), and assignment solved every $K$ steps, used in one of the experiments.

### Conflict Graph

The conflict graph follows IGAT-MARL [@rezaee2026]. For two drones $i$ and $j$ with relative position $p_{ij} = p_i - p_j$ and relative velocity $v_{ij} = v_i - v_j$, the time to the closest point of approach is

$$ t^{*}_{ij} = -\frac{p_{ij} \cdot v_{ij}}{\lVert v_{ij} \rVert^{2}} $$ {#eq:tcpa}

and the distance at that point, looking at most $H$ steps ahead, is

$$ d^{*}_{ij} = \left\lVert p_{ij} + v_{ij}\, \text{clip}(t^{*}_{ij}, 0, H) \right\rVert $$ {#eq:dcpa}

Two drones are connected by an edge when $d^{*}_{ij}$ is less than 9 units, three times the collision distance, and $0 \le t^{*}_{ij} \le H$, with a horizon of $H = 3$ steps. The number of edges of drone $i$ is its conflict count $n_i$. Its neighbours in the graph are sorted by $t^{*}$, and the first four fill the neighbour slots of the observation; unused slots are zero with their flag set to zero. Sorting by time to closest approach replaces the attention of IGAT-MARL with a fixed rule: the neighbour that would collide first comes first.

### Hazard Time

The PAH needs to know how soon the drone may collide with anything. For each drone the environment computes the steps until a collision with another drone, $\tau^{d}_i$, which is the smallest $t^{*}$ over its conflict edges, and the steps until the drone, at its current velocity, would reach the collision boundary of a disc, $\tau^{o}_i$. The hazard time is

$$ \tau_i = \min\left(\tau^{d}_i, \tau^{o}_i, H\right) $$ {#eq:tau}

so that $\tau_i = 3$ means that nothing is ahead within the horizon and $\tau_i$ close to 0 means that a collision is imminent.

## Reward Design {#sec:reward}

Each drone receives two reward signals at every step, a mission reward and a safety reward. The mission reward rewards progress towards the assigned target and penalizes distance:

$$ r^{m}_i = 0.4\, \frac{v_i \cdot \hat{u}_i}{v_{\max}} - 0.3\, \frac{d_i}{W} $$ {#eq:rmission}

where $\hat{u}_i$ is the unit vector from the drone to its target, $d_i$ the distance to the target, $v_{\max} = 5$ and $W = 500$. When all drones have reached their targets, every drone receives an additional bonus of 20. The safety reward depends on the clearance $c_i$, the smaller of the distance to the nearest other drone and the distance to the nearest disc surface:

$$ r^{s}_i = \begin{cases} -10 & c_i < 3 \\ -\frac{20 - c_i}{17} & 3 \le c_i < 20 \\ 0 & \text{otherwise} \end{cases} $$ {#eq:rsafety}

The safety reward is zero in open space, falls linearly inside a danger zone of 20 units and is $-10$ at a collision. The size of the danger zone and the collision penalty were chosen during tuning (@sec:protocol); with the first values, a danger zone of 9 units and a penalty of 1, a collision cost about as much as two steps of mission reward and the policy had little reason to avoid obstacles. The success bonus only shapes training; it is switched off during evaluation, which only counts outcomes.

Methods with a single value function learn from one combined reward, $r_i = 0.5\, r^{m}_i + 0.5\, r^{s}_i$. Methods with two value heads keep the two signals apart, as described next.

## Learning Algorithm {#sec:mappo}

### MAPPO with a Shared Actor

All learning methods except IPPO are versions of MAPPO [@yu2022]. The drones share one actor network: two hidden layers of 64 units with tanh activation, which output the mean of a Gaussian distribution over the two velocity components, with a learned standard deviation that does not depend on the state. The actor is trained with the clipped PPO objective [@schulman2017]

$$ L^{\text{clip}}(\theta) = \mathbb{E}\left[\min\left(\rho_{t}\tilde{A}_{t}, \text{clip}(\rho_{t}, 1-\epsilon, 1+\epsilon)\tilde{A}_{t}\right)\right] $$ {#eq:ppo}

where $\rho_{t}$ is the ratio between the probability of the action under the new and the old policy, $\epsilon = 0.2$, and $\tilde{A}_{t}$ is the advantage used to update the actor, defined below. The expectation runs over every drone and every step of the collected batch.

### Centralized Critic with Two Value Heads

The critic receives the observations of all drones joined into one vector, 250 numbers with five drones and 400 with eight, and so sees the whole team during training. It has the same two hidden layers as the actor. In the final design the critic body is followed by two linear heads: $V^{m}$ estimates the return of the mission reward and $V^{s}$ the return of the safety reward. Each head is trained on its own return with a squared error loss. The advantages of the two reward streams are computed separately with generalized advantage estimation [@schulman2016],

$$ \hat{A}^{k}_{i,t} = \sum_{l=0}^{T-t-1} {(\gamma\lambda)^{l}\, \delta^{k}_{i,t+l}}, \quad \delta^{k}_{i,t} = r^{k}_{i,t} + \gamma V^{k}(s_{t+1}) - V^{k}(s_{t}) $$ {#eq:gae}

for $k \in \{m, s\}$, with $\gamma = 0.99$ and $\lambda = 0.95$. Each advantage is normalized over the batch to zero mean and unit variance, written $z(\cdot)$, and the actor is updated with the weighted advantage

$$ \tilde{A}_{i,t} = \alpha_{i,t}\, z(\hat{A}^{m}_{i,t}) + (1 - \alpha_{i,t})\, z(\hat{A}^{s}_{i,t}) $$ {#eq:mixed}

The weight $\alpha_{i,t}$ lies between 0.1 and 0.9. A value near 0.9 means the update follows mainly the mission advantage, and a value near 0.1 means it follows mainly the safety advantage. How $\alpha$ is chosen is what distinguishes the methods compared in this thesis.

In the first version of the framework, as in the synopsis, the critic had a single head trained on the combined reward, and both advantages were computed against that one value. The diagnostic checks in @sec:prelim showed that the weighted advantage was then almost identical to the plain combined advantage, which left the weight with nothing to change. The second head was added for this reason.

### Training Loss

All parameters are trained together with one Adam optimizer [@kingma2015] on the loss

$$ L = -L^{\text{clip}} + c_v L^{V} - c_e \mathcal{H}[\pi_\theta] + c_p L^{\text{PAH}} $$ {#eq:loss}

where $L^{V}$ is the sum of the two value losses, $\mathcal{H}$ the entropy of the policy, $c_v = 0.5$, $c_e = 0.003$ and $c_p = 1$ for MAPPO with PAH ($c_p = 0$ otherwise). The gradient norm is clipped at 0.5.

## Priority Arbitration Head {#sec:pah}

The PAH turns the current situation of a drone into the weight $\alpha$. Its three inputs are the ones named in the synopsis: the hazard time $\tau$, the distance to the assigned target $d$ and the conflict count $n$. They are scaled to the range from 0 to 1,

$$ x_i = \left(\frac{\tau_i}{H}, \frac{d_i}{d_{\max}}, \frac{n_i}{N-1}\right) $$ {#eq:pahinput}

with $d_{\max} = 707.1$, the diagonal of the world. The network is deliberately small, with one hidden layer of 32 units and a ReLU activation, and one output passed through a sigmoid. The output is read as the predicted risk $p_i$, between 0 and 1, that a safety cost lies ahead, and the weight is

$$ \alpha_i = \alpha_{\max} - (\alpha_{\max} - \alpha_{\min})\, p_i $$ {#eq:pahalpha}

with $\alpha_{\min} = 0.1$ and $\alpha_{\max} = 0.9$. High risk therefore moves the update towards safety and low risk towards the mission. The limits keep both objectives in play at all times.

The PAH learns from the safety returns that the critic already computes. For every drone and step, the target is the observed safety cost scaled to the range of a probability,

$$ y_{i,t} = \text{clip}\left(-\frac{R^{s}_{i,t}}{\kappa}, 0, 1\right), \quad R^{s}_{i,t} = \hat{A}^{s}_{i,t} + V^{s}(s_t) $$ {#eq:risktarget}

where $R^{s}$ is the safety return used to train the safety head and $\kappa = 10$ is the size of the collision penalty. The PAH is trained by regression on this target,

$$ L^{\text{PAH}} = \mathbb{E}\left[(p_{i,t} - y_{i,t})^{2}\right] $$ {#eq:pahloss}

and the weight $\alpha$ is detached from the actor loss, so that no part of the policy gradient reaches the PAH. The head is updated in the same training loop and with the same optimizer as the actor and the critic, but its only learning signal is how much safety cost actually followed from situations like the current one. It does not copy a formula, and it can use all three inputs.

This design differs from the one in the synopsis, where the PAH was trained jointly with the actor through the policy gradient. That design was implemented first and was found to push the weight towards the mission precisely when danger was highest. @sec:bias explains why this happens. Two consequences of the final design are worth stating. First, the PAH affects only how the actor learns; at execution time the drones run the actor alone, so the PAH adds no computation in flight. Second, the PAH's own prediction is never an input of the actor, so the actor must learn from its observation when to be careful.

## Compared Methods {#sec:methods-list}

@tab:methods lists the methods. The first five share the same agent, observation and training code and differ only in the source of $\alpha$, the number of value heads or the assignment mode. They are used to measure the contribution of each component. The last five are the methods of the base papers, trained in the same environment.

Table: Methods compared in this thesis {#tab:methods w=1.9,1.1,1.5,2.0}
| Method | Critic | Assignment | Weight α or other difference |
|---|---|---|---|
| MAPPO + PAH (proposed) | two heads | every step | learned by the PAH |
| Fixed-weight MAPPO | two heads | every step | α = 0.5 |
| Hand-coded τ-rule MAPPO | two heads | every step | α = 0.1 + 0.8 τ/3, nothing learned |
| MAPPO + PAH (no assignment) | two heads | drone i to target i | learned by the PAH |
| Plain MAPPO | one head | every step | combined reward, no α |
| DA-MAPPO (2D) | one head | every step | all teammates' relative positions instead of the conflict graph |
| MAPPO | one head | fixed at reset | all teammates' relative positions |
| IPPO | local critic | fixed at reset | each drone's critic sees only its own observation |
| IGAT-style MAPPO | one head | fixed at reset | actor with graph attention over the conflict graph |
| RMAPPO | recurrent | fixed at reset | GRU actor and critic (@app:rmappo) |

The fixed weight of 0.5 is the usual equal weighting and is the comparison on which the main question rests. The hand-coded τ-rule uses the same three-input shape of decision as the PAH but with a hand-written formula that depends on the hazard time only; it tests whether learning adds anything beyond a sensible rule. The no-assignment variant removes the assignment mechanism completely and measures its contribution. Plain MAPPO removes the second value head and the weighting and measures their joint contribution.

### Base-Paper Methods

The base-paper methods were implemented to be faithful to the published methods while sharing everything else with the proposed framework. MAPPO and DA-MAPPO (2D) use the same agent as Plain MAPPO, with a single value head trained on the combined reward. Following DA-MAPPO, their observation contains the relative positions of all teammates, ordered by drone index, in place of the conflict graph slots, which gives 44 numbers with eight drones [@sheng2026]. MAPPO keeps the assignment found at the start of the episode, as the rigid-assignment baselines of the base paper do, while DA-MAPPO (2D) re-solves it at every step. IPPO has the same actor but each drone's critic sees only its own observation [@dewitt2020]. The IGAT-style method follows the architecture of IGAT-MARL inside MAPPO: each drone's own observation is encoded by one layer, then passed through two blocks of two graph attention layers with four heads, residual connections and layer normalization, where each drone may attend only to its conflict graph neighbours [@rezaee2026; @velickovic2018]. To keep the comparison fair its width is 64 and it uses no dropout, like the other networks. RMAPPO replaces the actor and the critic with GRU networks [@cho2014] trained on sequences of 16 steps [@yu2022].

The planning methods NavRL and EGO-Planner v2, which also appear in the DA-MAPPO comparison, were not included, because they are full three-dimensional navigation systems rather than learning methods that can be trained in the same environment.

## Training Protocol {#sec:protocol}

Every run trains one method at one stage from random initial weights for 8,000 episodes. There is no curriculum and no warm start from an earlier stage, so every method receives exactly the same training. Experience is collected in rollouts of 512 steps; each rollout is then used for 10 epochs of updates with minibatches of 64 drone steps. @tab:hyper lists all settings. They are identical for every method, which was checked on the stored configuration files of all 186 trained models.

Table: Training settings (shared by every method) {#tab:hyper w=2.6,1.6,2.6,1.6}
| Setting | Value | Setting | Value |
|---|---|---|---|
| Actor and critic hidden layers | 2 × 64, tanh | PAH network | 3, 32, 1 (ReLU, sigmoid) |
| Optimizer | Adam, learning rate 0.0003 | Gradient norm clip | 0.5 |
| Discount γ | 0.99 | GAE λ | 0.95 |
| PPO clip ε | 0.2 | Entropy coefficient | 0.003 |
| Value loss coefficient | 0.5 | PAH loss coefficient | 1.0 |
| Rollout length | 512 steps | Epochs, minibatch | 10, 64 |
| Episodes per run | 8,000 | α range | 0.1 to 0.9 |
| Danger zone, collision penalty | 20, 10 | Success bonus (training only) | 20 |
| Training seeds | 42 to 51 | Evaluation seed | 7001 |

The few settings that had to be chosen, the size of the danger zone, the collision penalty and the obstacle density, were tuned once and only on Plain MAPPO, using two separate seeds (101 and 102) that are never used for results. The chosen values were then frozen and applied to every method. This rule prevents any method, including the proposed one, from receiving settings tuned for it. The other settings follow common practice for PPO [@schulman2017; @yu2022].

Each method was trained with ten seeds, 42 to 51, at each stage. The number of seeds was fixed with a power calculation before training: with the spread between seeds measured in the first version, five seeds would have given a confidence interval of about ±2.5 points and ten seeds about ±1.6 points. In total 186 models were trained: nine methods with ten seeds at two stages, plus six RMAPPO seeds at Stage 3. All runs were trained on one laptop with an Apple M3 processor, four to six runs at a time, so that hardware differences cannot affect the comparison. A Stage 3 run of MAPPO with PAH took between 25 and 37 minutes.

## Evaluation Protocol {#sec:evaluation}

After training, every model was tested on 200 episodes with deterministic actions, using the mean of the policy's distribution, and with the evaluation seed 7001. Because the seed fixes the starting layouts, every model sees exactly the same 200 episodes, and differences between methods cannot come from easier or harder layouts.

Five measures are reported, following Table V of DA-MAPPO [@sheng2026]: the success rate, the collision rate and the timeout rate (as percentages of episodes), the average number of steps to complete an episode $T_{\text{ave}}$, and the average path length of a drone $L_{\text{ave}}$. The last two are computed on successful episodes only, so they are measured on different episodes for methods with different success rates and are treated as secondary. Collisions are also split into drone to drone and drone to obstacle. For the repeated base-paper experiments, two measures from IGAT-MARL are added [@rezaee2026]: the loss of separation, the number of drone pairs closer than three collision distances summed over an episode, and the average number of active conflict graph edges per step.

For each method and stage the success rate is averaged over the ten seeds and reported with the half-width of its 95% confidence interval. Two methods are compared by the difference of their means with a 95% Welch confidence interval [@welch1947], which does not assume equal variances:

$$ \bar{x}_1 - \bar{x}_2 \pm t_{0.975,\nu} \sqrt{\frac{s_1^2}{n_1} + \frac{s_2^2}{n_2}} $$ {#eq:welch}

where $\bar{x}$, $s^2$ and $n$ are the mean, variance and number of seeds of each method and $\nu$ the Welch degrees of freedom. A difference is called better when the whole interval lies above zero, worse when it lies below zero, and not settled otherwise. Only one comparison was fixed in advance as primary: MAPPO + PAH against Fixed-weight MAPPO at Stage 3. All other comparisons are secondary, and no correction for multiple comparisons was applied to them.

All 186 evaluations were run a second time from scratch and gave byte-identical results. Means are rounded to one decimal, and confidence intervals are computed from unrounded values. Training-time checks, made every 100 episodes on 20 episodes with a different seed, are used only to show learning curves and are never mixed with the final numbers.

## Deviations from the Approved Synopsis {#sec:deviations}

The research question and the objectives of the synopsis were kept. Several design details changed during the work, each for a reason found in the data. @tab:deviations lists them.

Table: Differences between the approved synopsis and the final work {#tab:deviations w=1.9,1.9,2.2}
| Synopsis | Final work | Reason |
|---|---|---|
| PAH trained jointly with the actor through the policy gradient | PAH trained by regression on the observed safety cost, in the same training loop, with no gradient from the actor loss | The policy gradient pushes α towards the mission in danger (@sec:bias) |
| No parameters added to the critic | Two value heads, mission and safety | With one head the weighted advantage was almost the plain advantage (@sec:prelim) |
| Time to collision between drones | Hazard time over drones and obstacles; the three PAH inputs are unchanged | Almost all collisions were with obstacles (@sec:prelim) |
| Obstacle readings in four directions | 24-ray range sensor | Same reason; closer to the base paper's LiDAR |
| Four-stage curriculum | Each stage trained from scratch; unseen swarm sizes tested at evaluation | Identical training for every method |
| PyBullet simulator | Custom two-dimensional environment | The question concerns the weighting, not flight dynamics |
| Four baselines | Nine methods, including the base papers' MARL baselines | The base papers' methods trained in the same environment |
| Three swarm sizes by three obstacle densities | One factor at a time: 10 to 50 discs, 3 to 10 drones | Wider ranges for each factor |
| Number of target reassignments per episode | Not measured | Remains open |

## Implementation and Reproducibility {#sec:implementation}

The environment, the agents and the evaluation were written in Python with NumPy, SciPy and PyTorch. Every component has unit tests: 18 tests for the environment, covering the range sensor, collisions, the hazard time, the assignment modes and the success definition; 8 for the base-paper agents; and 7 for the MAPPO agent, including a test that its update reproduces the first version's update exactly when configured like it. Each trained model is stored with its configuration file, its training history and its final weights, and all result tables and figures are produced by scripts from the stored evaluation files.
