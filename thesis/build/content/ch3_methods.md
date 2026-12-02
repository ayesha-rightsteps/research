# Materials and Methods {#ch:methods}

This chapter describes how the research was carried out. It first presents the research design and the experimental setup, and then formulates the coordination problem as a decentralized partially observable Markov decision process. It describes the simulation environment, the observation space with its three coordination components (Hungarian target assignment, the dynamic conflict graph and LiDAR-based obstacle sensing), the reward design, the MAPPO learning algorithm with a two-head centralized critic, and the Priority Arbitration Head. It then lists the compared methods, the training protocol, the performance metrics and the evaluation protocol with its statistical analysis. The chapter ends with the deviations of the final work from the approved synopsis and the reasons for each deviation.

## Research Design {#sec:design}

The research is quantitative and experimental, and it applies multi-agent deep reinforcement learning in a controlled two-dimensional simulation environment. Every method was trained in the same environment from randomly initialized weights and then evaluated on the same set of evaluation episodes, so that differences in performance can be attributed to the coordination mechanisms rather than to the setting. The primary hypothesis (H1 in @tab:rq), that a learned arbitration weight improves the mission success rate over a fixed weight with eight UAVs, was registered before the final training runs, together with the rule by which it would be accepted. All other comparisons are treated as secondary.

The research proceeded in five phases.

1. **Environment and baseline development.** A two-dimensional multi-UAV environment with moving targets, Hungarian assignment and a conflict graph was implemented, and a plain MAPPO baseline was verified in it.
2. **Preliminary framework.** A first version of the framework, close to the synopsis, was trained with three ways of choosing the arbitration weight.
3. **Diagnostic analysis and redesign.** Diagnostic checks on the trained preliminary models identified why the choice of weight made no difference, and the environment, the critic and the PAH were redesigned accordingly (@sec:prelim).
4. **Main experiments.** Nine methods, including the base-paper methods, were trained with ten random seeds at two difficulty stages and evaluated under a fixed protocol.
5. **Generalization experiments.** The trained models were evaluated without retraining under the experimental conditions of the base papers: different obstacle densities, swarm sizes, static targets, slower reassignment, sensor noise and timing.

This chapter describes the final framework. The preliminary framework and the diagnostic analysis are summarized in @sec:prelim, because they explain several design decisions of the final framework.

## Experimental Setup and Tools {#sec:tools}

The environment, the learning agents and the evaluation scripts were implemented in Python. @tab:tools lists the main software components and the hardware used.

Table: Software and hardware used in the experiments {#tab:tools w=1.8,4.0}
| Component | Use in this thesis |
|---|---|
| Python | Implementation language of the environment, agents and analysis scripts |
| NumPy | Environment dynamics, LiDAR ray casting, conflict graph and reward computation |
| SciPy | Hungarian algorithm (linear_sum_assignment) for target assignment; t distribution for confidence intervals |
| PyTorch | Neural networks (actor, critic, PAH, graph attention, recurrent layers) and the Adam optimizer |
| Matplotlib | Figures of the results |
| Hardware | One laptop with an Apple M3 processor and 16 GB of memory; four to six training runs in parallel |

All 186 trained models were trained on the same machine, so that hardware differences cannot affect the comparison. @fig:framework gives an overview of the proposed framework. During execution each UAV runs the same small actor network on its own observation. During training a centralized critic estimates two values, one for the mission objective and one for the safety objective, and the PAH determines the weight with which the two corresponding advantages enter the actor update.

![Overview of the proposed MAPPO framework with the Priority Arbitration Head](framework.png){#fig:framework w=5.77}

## Problem Formulation {#sec:formulation}

The joint target assignment and collision avoidance task is modelled as a decentralized partially observable Markov decision process (Dec-POMDP) [@oliehoek2016], written as the tuple

$$ \langle \mathcal{N}, S, \{A_i\}, P, \{O_i\}, r, \gamma \rangle $$ {#eq:decpomdp}

where $\mathcal{N} = \{1, \ldots, N\}$ is the set of UAVs, $S$ the state space (positions and velocities of all UAVs and targets, and the obstacle layout), $A_i$ the continuous action space of UAV $i$, $P$ the transition function, $O_i$ the observation space of UAV $i$, $r$ the reward function and $\gamma$ the discount factor. Each UAV is responsible for exactly one target at any time, and the assignment of targets to UAVs may change during an episode.

At each decision step $t$, every UAV $i$ receives an observation $o_{i,t}$, selects a velocity command $a_{i,t}$ from the shared policy $\pi_\theta(a_{i,t} \mid o_{i,t})$, and receives a mission reward and a safety reward (@sec:reward). The joint objective is to maximize the expected discounted return of the team.

An episode ends successfully when every UAV is within the target radius of its currently assigned target and no collision has occurred. It ends in failure at the first collision, either between two UAVs or between a UAV and an obstacle, and it is truncated as a timeout after 500 decision steps. Following DA-MAPPO [@sheng2026], the mission success condition is that all UAVs reach their assigned targets:

$$ \text{success} \iff \forall i \in \mathcal{N}: \lVert p_i - g_{\sigma(i)} \rVert \le R_{\text{tgt}} \;\; \text{and no collision before} $$ {#eq:success}

where $p_i$ is the position of UAV $i$, $g_{\sigma(i)}$ the position of its assigned target and $R_{\text{tgt}} = 25$ m the target radius. The same success function is used for every method and every assignment mode.

## Simulation Environment {#sec:env}

### World, UAVs and Targets

The environment is a square world of 500 m by 500 m, in which one distance unit corresponds to one metre and time advances in discrete decision steps. UAVs are modelled as holonomic point masses without heading. The action of UAV $i$ is a velocity command $a_i = (v_x, v_y)$, each component of which is clipped to the interval from $-5$ to $5$ m per step, and the position is updated as

$$ p_{i,t+1} = \text{clip}\left(p_{i,t} + a_{i,t},\, 0,\, W\right) $$ {#eq:dynamics}

where $W = 500$ m is the side length of the world. At the start of each episode the positions of UAVs and targets are drawn uniformly at random, with a minimum separation of 6 m between any two of them. Each target moves at a constant speed of 1 m per step in a random initial direction and reflects off the boundaries of the world and off the obstacles. The reflection distance from an obstacle is chosen so that a UAV hovering on its target can never touch the obstacle.

@fig:env shows an initial configuration of the eight-UAV setting with the current Hungarian assignment and the LiDAR beams of one UAV.

![Stage 3 environment with eight UAVs, their targets and twenty obstacles](env_illustration.png){#fig:env w=4.6}

### Obstacles and Collisions

Obstacles are static circles of radius 12 m. They are placed by rejection sampling so that no two obstacles overlap and every obstacle is at least 20 m away from every UAV start position and every target. A collision occurs when the centres of two UAVs are closer than the collision distance $R_{\text{col}} = 3$ m, or when the centre of a UAV is closer than 3 m to the surface of an obstacle. A UAV has reached its target when it is within the target radius of 25 m.

### Difficulty Stages

Two difficulty stages are used, following the stages of the synopsis. **Stage 2** contains five UAVs and ten obstacles, and **Stage 3** contains eight UAVs and twenty obstacles. Stage 1 of the synopsis, three UAVs with static targets, was used only with the preliminary framework and is not part of the final comparison, and Stage 4, generalization to unseen swarm sizes, is evaluated at test time (@sec:experiments). @tab:env lists the environment parameters.

Table: Environment parameters (identical for every method) {#tab:env w=2.8,1.5,1.5}
| Parameter | Stage 2 | Stage 3 |
|---|---|---|
| Number of UAVs N | 5 | 8 |
| Number of circular obstacles (radius 12 m) | 10 | 20 |
| World size | 500 m × 500 m | 500 m × 500 m |
| Maximum velocity per axis | 5 m per step | 5 m per step |
| Target speed | 1 m per step | 1 m per step |
| Collision distance | 3 m | 3 m |
| Target radius | 25 m | 25 m |
| Episode limit | 500 steps | 500 steps |
| LiDAR | 24 beams, range 100 m | 24 beams, range 100 m |

## Observation Space {#sec:obs}

Each UAV receives a local observation vector of 50 elements, which jointly encodes target assignment and collision avoidance information. @tab:obs lists its components. All components are scaled to approximately the interval from $-1$ to $1$ so that the network receives inputs of similar magnitude.

Table: Observation vector of one UAV {#tab:obs w=3.0,0.6,2.1}
| Component | Size | Normalization |
|---|---|---|
| Own position | 2 | divided by 500 |
| Own velocity | 2 | divided by 5 |
| Relative position of the assigned target (Hungarian assignment) | 2 | divided by 500 |
| LiDAR: distance to the nearest obstacle surface or boundary along 24 beams, 15° apart | 24 | divided by 100 |
| Four conflict neighbour slots, each with relative position, relative velocity and an occupancy flag | 20 | position by 500, velocity by 5 |

The first three components correspond to the elements listed in the synopsis: the position and velocity of the UAV, and the relative position of its current target computed by a minimum-cost Hungarian assignment at each decision step. The conflict neighbour slots contain the positions and velocities of the UAV's current conflict neighbours only. The obstacle information is provided by a 24-beam LiDAR instead of the four cardinal proximity readings of the synopsis, for the reasons explained in @sec:deviations.

### LiDAR-Based Obstacle Sensing

The LiDAR plays the role of the LiDAR sensor of DA-MAPPO [@sheng2026]. It casts 24 beams, 15° apart, from the position of the UAV, and each beam returns the distance to the first obstacle surface or boundary it meets, up to a range of 100 m. Because the UAVs have no heading, the beams are fixed in the world frame. A beam that meets nothing within the range returns the maximum value of 1 after normalization.

### Hungarian Target Assignment

At the start of every episode and after every decision step, targets are assigned to UAVs by solving a linear assignment problem with the Hungarian algorithm [@kuhn1955; @munkres1957],

$$ \sigma_t = \text{argmin}_{\sigma} \sum_{i=1}^{N} {\lVert p_i(t) - g_{\sigma(i)}(t) \rVert} $$ {#eq:hungarian}

where $p_i$ is the position of UAV $i$, $g_k$ the position of target $k$ and $\sigma$ ranges over all one-to-one assignments of targets to UAVs. The cost of an assignment is therefore the total Euclidean distance between UAVs and their targets. The implementation uses the linear_sum_assignment function of SciPy. Because the assignment is recomputed at every decision step, a UAV may switch to a different target when the targets move; this is the real-time reassignment mechanism of DA-MAPPO. @alg:hungarian gives the procedure.

Algorithm: Real-time Hungarian target assignment at decision step t {#alg:hungarian}
**Input:** UAV positions $p_1, \ldots, p_N$; target positions $g_1, \ldots, g_N$; assignment mode
**Output:** assignment $\sigma_t$ and assigned-target offsets for the observations
**if** mode is real-time **or** $t = 0$ **then**
  **for** $i = 1$ **to** $N$ **do**
    **for** $k = 1$ **to** $N$ **do**
      $c_{ik} \leftarrow \lVert p_i - g_k \rVert$
    **end for**
  **end for**
  $\sigma_t \leftarrow$ Hungarian($C$)  (minimum total distance)
**else**
  $\sigma_t \leftarrow \sigma_{t-1}$  (assignment kept)
**end if**
**for** $i = 1$ **to** $N$ **do**
  target offset of UAV $i \leftarrow (g_{\sigma_t(i)} - p_i) / W$
**end for**
**return** $\sigma_t$

Besides real-time assignment, three other assignment modes are used by the compared methods: the assignment is solved once at the start of the episode and then kept (fixed at reset, the rigid assignment of the base-paper baselines); no assignment mechanism is used at all, so that UAV $i$ always pursues target $i$ (no assignment); and the assignment is solved every $K$ decision steps, which is used in one generalization experiment.

### Dynamic Conflict Graph

The conflict graph follows IGAT-MARL [@rezaee2026] and the conflict detection literature [@kuchar2000]. For two UAVs $i$ and $j$ with relative position $p_{ij} = p_i - p_j$ and relative velocity $v_{ij} = v_i - v_j$, the time to the closest point of approach (TCPA) under constant velocities is

$$ t^{*}_{ij} = -\frac{p_{ij} \cdot v_{ij}}{\lVert v_{ij} \rVert^{2}} $$ {#eq:tcpa}

and the distance at the closest point of approach (DCPA), restricted to a look-ahead horizon of $H$ steps, is

$$ d^{*}_{ij} = \left\lVert p_{ij} + v_{ij}\, \text{clip}(t^{*}_{ij}, 0, H) \right\rVert $$ {#eq:dcpa}

Two UAVs are connected by a conflict edge when $d^{*}_{ij}$ is smaller than the danger threshold of 9 m, three times the collision distance, and $0 \le t^{*}_{ij} \le H$, with a horizon of $H = 3$ steps. The number of conflict edges of UAV $i$ is its conflict neighbourhood count $n_{\text{conflict},i}$. The conflict neighbours are sorted by TCPA, and the first four fill the conflict neighbour slots of the observation; unused slots are set to zero together with their occupancy flag. Sorting by TCPA replaces the learned attention of IGAT-MARL with a fixed priority rule: the neighbour that would be reached first is listed first. The graph is rebuilt at every decision step (@alg:conflict).

Algorithm: Construction of the dynamic conflict graph at one decision step {#alg:conflict}
**Input:** positions $p_i$ and velocities $v_i$ of all UAVs; horizon $H = 3$; danger threshold $d_{\text{danger}} = 9$ m
**Output:** conflict edges $E$, conflict counts $n_{\text{conflict},i}$, neighbour slots
$E \leftarrow \emptyset$
**for** every pair of UAVs $(i, j)$ with $i < j$ **do**
  $p_{ij} \leftarrow p_i - p_j$;  $v_{ij} \leftarrow v_i - v_j$
  $t^{*}_{ij} \leftarrow -(p_{ij} \cdot v_{ij}) / \lVert v_{ij} \rVert^{2}$  (TCPA, @eq:tcpa)
  $d^{*}_{ij} \leftarrow \lVert p_{ij} + v_{ij}\, \text{clip}(t^{*}_{ij}, 0, H) \rVert$  (DCPA, @eq:dcpa)
  **if** $d^{*}_{ij} < d_{\text{danger}}$ **and** $0 \le t^{*}_{ij} \le H$ **then**
    add edge $(i, j)$ to $E$
  **end if**
**end for**
**for** each UAV $i$ **do**
  $n_{\text{conflict},i} \leftarrow$ number of edges of $i$ in $E$
  sort the neighbours of $i$ in $E$ by increasing $t^{*}$
  fill four slots with relative position, relative velocity and flag 1; empty slots are zero
**end for**

### Time-to-Collision

The PAH requires an estimate of how soon a UAV may collide with anything. For each UAV the environment computes two quantities. The first is the time-to-collision with another UAV, $\tau^{\text{uav}}_i$, defined as the smallest TCPA over the conflict edges of UAV $i$ (and $H$ if it has none). The second is the time-to-collision with an obstacle, $\tau^{\text{obs}}_i$, the number of steps until the UAV, moving at its current velocity, reaches the collision boundary of an obstacle, that is, a circle of radius $12 + 3 = 15$ m around the obstacle centre. For an obstacle with centre $c$ this is the smallest positive root $t$ of $\lVert p_i - c + v_i t \rVert = 15$. The time-to-collision used by the PAH is

$$ \tau_{\text{collision},i} = \min\left(\tau^{\text{uav}}_i, \tau^{\text{obs}}_i, H\right) $$ {#eq:tau}

so that $\tau_{\text{collision}} = 3$ means that no collision is predicted within the horizon and a value close to 0 means that a collision is imminent. The synopsis defined the time-to-collision with respect to other UAVs only; its extension to obstacles is one of the redesign decisions (@sec:deviations).

## Reward Design {#sec:reward}

Each UAV receives two reward signals at every decision step: a mission reward that represents the target assignment objective and a safety reward that represents the collision avoidance objective. The mission reward rewards progress towards the assigned target and penalizes the remaining distance:

$$ r^{m}_i = 0.4\, \frac{v_i \cdot \hat{u}_i}{v_{\max}} - 0.3\, \frac{d_{\text{target},i}}{W} $$ {#eq:rmission}

where $\hat{u}_i$ is the unit vector from the UAV to its assigned target, $d_{\text{target},i}$ the distance to that target, $v_{\max} = 5$ m per step and $W = 500$ m. When all UAVs have reached their targets, every UAV receives an additional team bonus of 20. The safety reward depends on the clearance $c_i$, the smaller of the distance to the nearest other UAV and the distance to the nearest obstacle surface:

$$ r^{s}_i = \begin{cases} -10 & c_i < 3 \\ -\frac{20 - c_i}{17} & 3 \le c_i < 20 \\ 0 & \text{otherwise} \end{cases} $$ {#eq:rsafety}

The safety reward is zero in open airspace, decreases linearly inside a danger zone of 20 m and equals $-10$ at a collision. The size of the danger zone and the collision penalty were selected during hyperparameter tuning (@sec:protocol). With the initial values, a danger zone of 9 m and a penalty of 1, a collision cost about as much as two steps of mission reward, and the policy had little incentive to avoid obstacles. The team bonus is used only during training; it is set to zero during evaluation, which counts only episode outcomes.

Methods with a single value function learn from one combined reward with fixed reward coefficients,

$$ r_i = 0.5\, r^{m}_i + 0.5\, r^{s}_i $$ {#eq:rcombined}

which is the usual static reward weighting. Methods with two value heads keep the two reward signals separate, as described in @sec:mappo.

## Learning Algorithm {#sec:mappo}

### MAPPO with a Shared Actor

All learning methods except IPPO are variants of MAPPO [@yu2022] under the CTDE paradigm. The UAVs share the parameters $\theta$ of one actor network with two hidden layers of 64 units and tanh activations. The actor outputs the mean $\mu_\theta(o_i)$ of a diagonal Gaussian distribution over the two velocity components, and the standard deviation is a learned parameter that does not depend on the observation, with its logarithm clamped to the interval from $-4$ to $1.5$:

$$ \pi_\theta(a_i \mid o_i) = \mathcal{N}\left(a_i;\, \mu_\theta(o_i),\, \text{diag}(\sigma^{2})\right) $$ {#eq:policy}

During training actions are sampled from this distribution; during evaluation the mean action is used. Because all UAVs share one actor whose input size does not depend on the number of UAVs, the same trained actor can be executed with any swarm size. The actor is trained with the clipped surrogate objective of PPO [@schulman2017],

$$ L^{\text{clip}}(\theta) = \mathbb{E}\left[\min\left(\rho_{t}\tilde{A}_{t}, \text{clip}(\rho_{t}, 1-\epsilon, 1+\epsilon)\tilde{A}_{t}\right)\right] $$ {#eq:ppo}

where $\rho_{t} = \pi_\theta(a_t \mid o_t) / \pi_{\theta_{\text{old}}}(a_t \mid o_t)$ is the probability ratio between the new and the old policy, $\epsilon = 0.2$ is the clipping parameter and $\tilde{A}_{t}$ is the advantage used to update the actor, defined below. The expectation is taken over every UAV and every step of the collected batch.

### Centralized Critic with Two Value Heads

The centralized critic receives the observations of all UAVs concatenated into one vector, 250 elements with five UAVs and 400 with eight, and therefore observes the whole team during training. It has the same two hidden layers as the actor. In the final framework the critic body is followed by two linear output heads: $V^{m}$ estimates the return of the mission reward and $V^{s}$ the return of the safety reward. Each head is trained on its own return with a squared error loss. The advantages of the two reward streams are computed separately with generalized advantage estimation (GAE) [@schulman2016],

$$ \hat{A}^{k}_{i,t} = \sum_{l=0}^{T-t-1} {(\gamma\lambda)^{l}\, \delta^{k}_{i,t+l}}, \quad \delta^{k}_{i,t} = r^{k}_{i,t} + \gamma V^{k}(s_{t+1}) - V^{k}(s_{t}) $$ {#eq:gae}

for $k \in \{m, s\}$, with $\gamma = 0.99$ and $\lambda = 0.95$. Each advantage is normalized over the batch to zero mean and unit variance, denoted $z(\cdot)$, and the actor is updated with the arbitrated advantage

$$ \tilde{A}_{i,t} = \alpha_{i,t}\, z(\hat{A}^{m}_{i,t}) + (1 - \alpha_{i,t})\, z(\hat{A}^{s}_{i,t}) $$ {#eq:mixed}

The arbitration weight $\alpha_{i,t}$ lies between 0.1 and 0.9. A value close to 0.9 means that the update follows mainly the mission advantage, and a value close to 0.1 means that it follows mainly the safety advantage. The way in which $\alpha$ is determined is what distinguishes the methods compared in this thesis.

In the preliminary framework, as in the synopsis, the critic had a single head trained on the combined reward, and both advantages were computed against that single value. The diagnostic analysis (@sec:prelim) showed that the arbitrated advantage was then almost identical to the combined advantage, so that the arbitration weight had no effect on learning. The second value head was introduced for this reason.

### Training Objective

All parameters are trained jointly with a single Adam optimizer [@kingma2015] on the loss

$$ L = -L^{\text{clip}} + c_v L^{V} - c_e \mathcal{H}[\pi_\theta] + c_p L^{\text{PAH}} $$ {#eq:loss}

where $L^{V}$ is the sum of the two value losses, $\mathcal{H}$ the entropy of the policy, $c_v = 0.5$, $c_e = 0.003$, and $c_p = 1$ for MAPPO with PAH ($c_p = 0$ for all other methods). The gradient norm is clipped at 0.5.

## Priority Arbitration Head {#sec:pah}

### Inputs and Architecture

The Priority Arbitration Head (PAH) maps the current situation of a UAV to the arbitration weight $\alpha$. Its three inputs are those specified in the synopsis: the time-to-collision $\tau_{\text{collision}}$, the distance to the assigned target $d_{\text{target}}$ and the conflict neighbourhood count $n_{\text{conflict}}$. They are normalized to the interval from 0 to 1,

$$ x_i = \left(\frac{\tau_{\text{collision},i}}{H}, \frac{d_{\text{target},i}}{d_{\max}}, \frac{n_{\text{conflict},i}}{N-1}\right) $$ {#eq:pahinput}

where $d_{\max} = 707.1$ m is the diagonal of the world. The PAH is a lightweight feedforward network with one hidden layer of 32 units and a ReLU activation, followed by a single output with a sigmoid activation. The output is interpreted as the predicted risk $p_i \in (0, 1)$ that a safety cost lies ahead, and the arbitration weight is

$$ \alpha_i = \alpha_{\max} - (\alpha_{\max} - \alpha_{\min})\, p_i $$ {#eq:pahalpha}

with $\alpha_{\min} = 0.1$ and $\alpha_{\max} = 0.9$, so that $\alpha_i = 0.9 - 0.8\, p_i$. A high predicted risk therefore moves the update towards the safety objective, and a low risk moves it towards the mission objective. The bounds ensure that both objectives always contribute to the update.

### Learning the Collision Risk

The PAH is trained from the safety returns that the critic already computes. For every UAV and every step, the training target is the observed safety cost scaled to the interval of a probability,

$$ y_{i,t} = \text{clip}\left(-\frac{R^{s}_{i,t}}{\kappa}, 0, 1\right), \quad R^{s}_{i,t} = \hat{A}^{s}_{i,t} + V^{s}(s_t) $$ {#eq:risktarget}

where $R^{s}$ is the safety return used to train the safety value head and $\kappa = 10$ is the magnitude of the collision penalty. A target of 1 therefore indicates that a collision followed the situation, a target of 0 indicates that no safety cost followed, and intermediate values indicate time spent in the danger zone. The PAH is trained by regression on this target with the mean squared error

$$ L^{\text{PAH}} = \mathbb{E}\left[(p_{i,t} - y_{i,t})^{2}\right] $$ {#eq:pahloss}

The arbitration weight $\alpha$ is detached from the computational graph of the actor loss, so that no part of the policy gradient reaches the PAH. The PAH is updated in the same training loop and with the same optimizer as the actor and the critic, but its only learning signal is the safety cost that actually followed from similar situations. It does not reproduce a fixed formula, and it can use all three of its inputs.

### Design Rationale

This design differs from the synopsis, in which the PAH was trained jointly with the actor through the policy gradient. That design was implemented first and was found to push the arbitration weight towards the mission objective precisely when the danger was highest; @sec:bias derives why this happens. The final design keeps the three inputs, the lightweight architecture and the joint training loop of the synopsis, and changes only the learning signal. It has two further consequences. First, the PAH affects only how the actor learns; at execution time the UAVs run the actor alone, so the PAH adds no computation during flight. Second, the predicted risk is not an input of the actor, so the actor must learn from its own observation when to act cautiously. @alg:training summarizes the complete training procedure.

Algorithm: Training procedure of MAPPO with the Priority Arbitration Head {#alg:training}
**Input:** environment of one stage; seed; actor $\pi_\theta$, two-head critic $(V^{m}, V^{s})$, PAH $f_\phi$
initialize $\theta$, the critic parameters and $\phi$ randomly; episode counter $e \leftarrow 0$
**while** $e < 8000$ **do**
  **for** $t = 1$ **to** 512 **do**  (rollout)
    **for** each UAV $i$ **do** sample $a_{i,t} \sim \pi_\theta(\cdot \mid o_{i,t})$ **end for**
    execute the joint action; receive $r^{m}_{i,t}$, $r^{s}_{i,t}$ and the next observations
    store $o_{i,t}$, $a_{i,t}$, $r^{m}_{i,t}$, $r^{s}_{i,t}$, $V^{m}$, $V^{s}$ and the PAH inputs $x_{i,t}$
    **if** the episode has ended **then** reset the environment; $e \leftarrow e + 1$ **end if**
  **end for**
  compute $\hat{A}^{m}$, $\hat{A}^{s}$ with GAE (@eq:gae) and the returns $R^{m}$, $R^{s}$
  normalize: $z(\hat{A}^{m})$, $z(\hat{A}^{s})$
  **for** epoch $= 1$ **to** 10 **do**
    **for** each minibatch of 64 UAV steps **do**
      $p \leftarrow f_\phi(x)$;  $\alpha \leftarrow 0.9 - 0.8\, p$  (detached for the actor)
      $\tilde{A} \leftarrow \alpha\, z(\hat{A}^{m}) + (1 - \alpha)\, z(\hat{A}^{s})$  (@eq:mixed)
      $y \leftarrow \text{clip}(-R^{s}/10, 0, 1)$  (@eq:risktarget)
      $L \leftarrow -L^{\text{clip}}(\tilde{A}) + 0.5\, L^{V} - 0.003\, \mathcal{H} + 1.0 \cdot \text{mean}((p - y)^{2})$
      update all parameters with Adam; clip the gradient norm at 0.5
    **end for**
  **end for**
**end while**
**return** the trained actor $\pi_\theta$ (the critic and the PAH are not needed at execution)

## Compared Methods {#sec:methods-list}

@tab:methods lists the methods compared in this thesis. The first five share the same agent, observation and training code and differ only in the source of $\alpha$, the number of value heads or the assignment mode; they form the ablation study. The last five are the methods of the base papers, trained in the same environment.

Table: Methods compared in this thesis {#tab:methods w=1.9,1.1,1.5,2.0}
| Method | Critic | Assignment | Arbitration weight or other difference |
|---|---|---|---|
| MAPPO + PAH (proposed) | two heads | real-time | learned by the PAH |
| Fixed-weight MAPPO | two heads | real-time | α = 0.5 (fixed coefficient) |
| Hand-coded τ-rule MAPPO | two heads | real-time | α = 0.1 + 0.8 τ/3, nothing learned |
| MAPPO + PAH (no assignment) | two heads | UAV i to target i | learned by the PAH |
| Plain MAPPO | one head | real-time | combined reward, no α |
| DA-MAPPO (2D) | one head | real-time | relative positions of all teammates instead of the conflict graph |
| MAPPO | one head | fixed at reset | relative positions of all teammates |
| IPPO | local critic | fixed at reset | each UAV's critic uses only its own observation |
| IGAT-style MAPPO | one head | fixed at reset | actor with graph attention over the conflict graph |
| RMAPPO | recurrent | fixed at reset | GRU actor and critic (@app:rmappo) |

### Ablation Methods

Fixed-weight MAPPO uses the usual equal weighting of 0.5 and is the fixed-coefficient baseline on which the primary hypothesis rests. Hand-coded τ-rule MAPPO computes the arbitration weight with a hand-written formula that depends only on the time-to-collision; it tests whether learning adds value beyond a reasonable rule. MAPPO + PAH (no assignment) removes the assignment mechanism completely and measures its contribution. Plain MAPPO removes the second value head and the arbitration and measures their joint contribution. Comparing DA-MAPPO (2D) with Plain MAPPO isolates the conflict graph observation, because the two methods differ only in how teammates are observed.

### Base-Paper Methods

The base-paper methods were implemented to follow the published methods while sharing everything else with the proposed framework. MAPPO and DA-MAPPO (2D) use the same agent as Plain MAPPO, with a single value head trained on the combined reward. Following DA-MAPPO, their observation contains the relative positions of all teammates, ordered by UAV index, in place of the conflict neighbour slots, which gives 44 elements with eight UAVs [@sheng2026]. MAPPO keeps the assignment found at the start of the episode, like the rigid-assignment baselines of the base paper, while DA-MAPPO (2D) solves the assignment at every decision step. IPPO uses the same actor, but each UAV's critic sees only its own observation [@dewitt2020]. The IGAT-style method reproduces the architecture of IGAT-MARL within MAPPO: each UAV's own observation is encoded by one layer and then passed through two blocks of two graph attention layers with four heads, residual connections and layer normalization, in which each UAV attends only to its conflict graph neighbours [@rezaee2026; @velickovic2018; @he2016; @ba2016]. For a fair comparison its width is 64 and it uses no dropout, like the other networks. RMAPPO replaces the actor and the critic with GRU networks [@cho2014] trained on sequences of 16 steps [@yu2022].

These methods cover the four baselines of the synopsis: standard MAPPO without real-time assignment and without the conflict graph (MAPPO), DA-MAPPO ported to two dimensions without a conflict graph (DA-MAPPO (2D)), and IGAT-MARL with a fixed assignment (IGAT-style MAPPO). The fourth synopsis baseline, a replication of the original DA-MAPPO, could not be run in the same environment because the original method was developed for a three-dimensional Gazebo simulator; its published results are compared with ours through the ranking of methods instead (@sec:vsbase). The planning methods NavRL and EGO-Planner v2 of the DA-MAPPO comparison were not included, because they are complete three-dimensional navigation systems rather than learning methods that can be trained in this environment.

## Training Protocol {#sec:protocol}

### Hyperparameters

Every run trains one method at one stage from randomly initialized weights for 8,000 episodes. There is no curriculum and no warm start from an earlier stage, so every method receives exactly the same training. Experience is collected in rollouts of 512 steps, and each rollout is used for 10 epochs of updates with minibatches of 64 UAV steps. @tab:hyper lists all hyperparameters. They are identical for every method, which was verified on the stored configuration files of all 186 trained models.

Table: Training hyperparameters (shared by every method) {#tab:hyper w=2.6,1.6,2.6,1.6}
| Hyperparameter | Value | Hyperparameter | Value |
|---|---|---|---|
| Actor and critic hidden layers | 2 × 64, tanh | PAH network | 3, 32, 1 (ReLU, sigmoid) |
| Optimizer | Adam, learning rate 0.0003 | Gradient norm clip | 0.5 |
| Discount factor γ | 0.99 | GAE parameter λ | 0.95 |
| PPO clip ε | 0.2 | Entropy coefficient | 0.003 |
| Value loss coefficient | 0.5 | PAH loss coefficient | 1.0 |
| Rollout length | 512 steps | Epochs, minibatch size | 10, 64 |
| Episodes per run | 8,000 | Range of α | 0.1 to 0.9 |
| Danger zone, collision penalty | 20 m, 10 | Team bonus (training only) | 20 |
| Training seeds | 42 to 51 | Evaluation seed | 7001 |

### Tuning Rule

The few parameters that had to be selected, namely the size of the danger zone, the collision penalty and the obstacle density, were tuned once and only on Plain MAPPO, using two separate seeds (101 and 102) that were never used for results. The selected values were then frozen and applied to every method. This rule prevents any method, including the proposed method, from receiving hyperparameters tuned for it. The remaining hyperparameters follow common practice for PPO and MAPPO [@schulman2017; @yu2022].

### Random Seeds and Computation

Each method was trained with ten random seeds, 42 to 51, at each stage. The number of seeds was fixed by a power calculation before training: with the seed-to-seed variation measured in the preliminary framework, five seeds would have given a confidence interval of about ±2.5 percentage points and ten seeds about ±1.6 percentage points. In total 186 models were trained: nine methods with ten seeds at two stages, and six RMAPPO seeds at Stage 3. @tab:compute gives the training time per run.

Table: Training time per run in minutes (minimum, mean, maximum over seeds) {#tab:compute w=2.6,1.6,1.6}
| Method | Stage 2 | Stage 3 |
|---|---|---|
| MAPPO + PAH | 14, 16, 18 | 25, 30, 37 |
| Fixed-weight MAPPO | 15, 17, 20 | 21, 26, 31 |
| Hand-coded τ-rule MAPPO | 12, 16, 19 | 24, 29, 36 |
| MAPPO + PAH (no assignment) | 18, 20, 22 | 29, 34, 39 |
| Plain MAPPO | 9, 12, 15 | 14, 16, 20 |
| IGAT-style MAPPO | 41, 42, 43 | 60, 70, 78 |
| DA-MAPPO (2D) | 10, 15, 19 | 18, 25, 31 |
| MAPPO | 16, 18, 20 | 22, 25, 34 |
| IPPO | 17, 19, 23 | 31, 39, 46 |
| RMAPPO | not trained | 213, 247, 257 |
Note: four to six runs were trained in parallel on one laptop, so the times include contention between runs.

## Performance Metrics {#sec:metrics}

The evaluation measures follow the synopsis and Table V of DA-MAPPO [@sheng2026], with two additional measures from IGAT-MARL [@rezaee2026]. Let $E$ be the number of evaluation episodes of a model and $E_s$ the number of successful episodes.

**Mission success rate.** The primary measure is the percentage of episodes in which all UAVs reach their assigned targets without any collision within the time limit (@eq:success):

$$ \text{MSR} = \frac{E_s}{E} \times 100\% $$ {#eq:msr}

**Collision rate and timeout rate.** The collision rate is the percentage of episodes that end in a collision, and the timeout rate the percentage that reach 500 steps without success or collision. The three rates sum to 100%.

**Inter-UAV and obstacle collision counts.** Collisions are further divided into collisions between two UAVs and collisions between a UAV and an obstacle, counted over all evaluation episodes of a method.

**Average completion time.** The average number of decision steps of a successful episode,

$$ T_{\text{ave}} = \frac{1}{E_s} \sum_{e=1}^{E_s} T_e $$ {#eq:tave}

where $T_e$ is the length of successful episode $e$.

**Average trajectory length per UAV.** The average distance flown by one UAV in a successful episode,

$$ L_{\text{ave}} = \frac{1}{E_s N} \sum_{e=1}^{E_s} \sum_{i=1}^{N} \sum_{t=1}^{T_e} \lVert p_{i,t} - p_{i,t-1} \rVert $$ {#eq:lave}

$T_{\text{ave}}$ and $L_{\text{ave}}$ are computed on successful episodes only, so they are based on different episodes for methods with different success rates, and they are treated as secondary measures.

**Loss of separation and active edges.** For the repeated IGAT-MARL experiments, the loss of separation (LoS) counts the UAV pairs that are closer than three collision distances (9 m), summed over the steps of an episode and averaged over episodes. The number of active conflict edges per step measures how often the conflict graph is active.

**Decision time.** The wall-clock time needed to compute the actions of the whole swarm in one decision step, measured on one processor thread.

## Evaluation Protocol and Statistical Analysis {#sec:evaluation}

### Evaluation Procedure

After training, every model was evaluated on 200 episodes with deterministic actions, using the mean of the policy distribution, and with the evaluation seed 7001. Because the seed fixes the initial configurations, every model is evaluated on exactly the same 200 episodes, and differences between methods cannot arise from easier or harder configurations. @alg:eval summarizes the procedure.

Algorithm: Evaluation of one trained model {#alg:eval}
**Input:** trained actor $\pi_\theta$; stage; evaluation seed 7001; number of episodes $E = 200$
create the environment with seed 7001 and team bonus 0
**for** $e = 1$ **to** $E$ **do**
  reset the environment (same initial configuration for every model)
  **repeat**
    **for** each UAV $i$ **do** $a_{i,t} \leftarrow \mu_\theta(o_{i,t})$  (mean action) **end for**
    execute the joint action and record collisions, positions and time
  **until** success, collision or 500 steps
  record the outcome; for a success also record $T_e$ and the path lengths
**end for**
**return** MSR, collision rate, timeout rate, $T_{\text{ave}}$, $L_{\text{ave}}$ and collision counts

### Statistical Analysis

For each method and stage, the mission success rate is averaged over the ten seeds and reported with the half-width of its 95% confidence interval, based on the t distribution with nine degrees of freedom. Two methods are compared through the difference of their mean success rates with a 95% Welch confidence interval [@welch1947], which does not assume equal variances:

$$ \bar{x}_1 - \bar{x}_2 \pm t_{0.975,\nu} \sqrt{\frac{s_1^2}{n_1} + \frac{s_2^2}{n_2}} $$ {#eq:welch}

where $\bar{x}$, $s^2$ and $n$ are the mean, variance and number of seeds of each method and $\nu$ is the Welch degrees of freedom,

$$ \nu = \frac{\left(s_1^2/n_1 + s_2^2/n_2\right)^{2}}{\frac{(s_1^2/n_1)^{2}}{n_1 - 1} + \frac{(s_2^2/n_2)^{2}}{n_2 - 1}} $$ {#eq:welchdf}

A difference is called statistically significant when its 95% confidence interval excludes zero, and not statistically significant otherwise. In the generalization experiments, where the same models are evaluated in two conditions, the change of a method between conditions is computed over the same seeds with a paired 95% t interval.

**Decision rule for the primary hypothesis.** H1 is accepted if the 95% Welch confidence interval of the difference in mission success between MAPPO + PAH and Fixed-weight MAPPO at Stage 3 lies entirely above zero. This rule and the comparison were fixed before the final training runs. All other comparisons are secondary, and no correction for multiple comparisons was applied to them.

### Reproducibility of the Evaluation

All 186 evaluations were repeated from scratch and produced byte-identical results. Means are rounded to one decimal place, and confidence intervals are computed from unrounded values. Training-time evaluations, performed every 100 episodes on 20 episodes with a different seed (999), are used only to show learning curves and are never combined with the final results.

## Deviations from the Approved Synopsis {#sec:deviations}

The research problem and the three objectives of the synopsis were retained. Several design details changed during the research, each for a reason found in the data. @tab:deviations lists the deviations and the reason for each.

Table: Deviations of the final work from the approved synopsis {#tab:deviations w=1.9,1.9,2.2}
| Synopsis | Final work | Reason |
|---|---|---|
| PAH jointly trained with the MAPPO actor through the same policy gradient update | PAH trained by regression on the observed safety cost, in the same training loop, with no gradient from the actor loss | The policy gradient pushes α towards the mission objective in dangerous states (@sec:bias) |
| No parameters added to the centralized critic | Two value heads, for the mission and safety returns | With one head the arbitrated advantage was almost identical to the combined advantage (@sec:prelim) |
| Time-to-collision between UAVs | Time-to-collision over UAVs and obstacles; the three PAH inputs are unchanged | Almost all collisions were with obstacles (@sec:prelim) |
| Obstacle proximity readings in four cardinal directions | 24-beam LiDAR | Same reason; closer to the LiDAR of DA-MAPPO |
| Four-stage curriculum | Stages 2 and 3 each trained from scratch; Stage 4 (unseen swarm sizes) evaluated at test time; Stage 1 used only with the preliminary framework | Identical training for every method |
| PyBullet simulator | Custom two-dimensional environment | The research question concerns objective arbitration, not flight dynamics |
| Four baselines, including a replication of the original DA-MAPPO | Nine methods, including the MARL baselines of the base papers; the original DA-MAPPO results compared by ranking | The original DA-MAPPO is a three-dimensional Gazebo method |
| Three swarm sizes by three obstacle densities | One factor at a time: 10 to 50 obstacles, 3 to 10 UAVs | Wider ranges for each factor |
| Number of target reassignments per episode | Not measured | Remains a limitation |

## Implementation and Reproducibility {#sec:implementation}

The environment, the agents and the evaluation were implemented in Python with NumPy, SciPy and PyTorch. Every component has unit tests: 18 tests for the environment, covering the LiDAR, collisions, the time-to-collision, the assignment modes and the success definition; 8 tests for the base-paper agents; and 7 tests for the MAPPO agent, including a test that its update reproduces the update of the preliminary framework exactly when configured like it. Each trained model is stored with its configuration file, its training history and its final weights, and all result tables and figures are generated by scripts from the stored evaluation files.
