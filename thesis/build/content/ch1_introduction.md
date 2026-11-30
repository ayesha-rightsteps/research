# Introduction {#ch:intro}

Small unmanned aerial vehicles (UAVs) have moved from military and specialist use into everyday civilian work. They are used to inspect power lines and bridges, to map farmland, to search for survivors after floods and earthquakes, and to set up temporary communication links where the ground network has failed [@govinda2025; @xu2026]. Many of these missions are too large for one vehicle. A search area of several square kilometres, or a set of moving people or vehicles that must be followed, calls for several UAVs that fly at the same time and share the airspace. Once several vehicles fly together, the problem is no longer only how one vehicle reaches one place. It becomes a problem of coordination.

This chapter introduces that coordination problem, explains why the two parts of it are usually solved separately and why that is a weakness, and states the objectives, the questions and the contributions of this thesis. It ends with an outline of the remaining chapters.

## Background {#sec:background}

Consider five drones sent into a disaster area to follow five moving targets, for example rescue teams on foot whose positions must be watched. Two decisions have to be made all the time. The first is an assignment decision: which drone follows which target. Because the targets move, the best pairing found at the start may no longer be the best a minute later. The second is a motion decision: how each drone flies to its target without hitting a building, a tree or another drone. The two decisions depend on each other. A pairing that looks cheap on a map may send two drones across each other's paths or through a cluttered area, and a drone that swerves to avoid a collision may fall behind its target so that another pairing becomes better.

Classical approaches separate the two decisions. Task allocation methods, such as the Hungarian algorithm for one to one assignment [@kuhn1955; @munkres1957] or market-based and consensus-based auctions [@gerkey2004; @choi2009], decide who goes where. Planning and reactive methods, such as A* search [@hart1968], rapidly exploring random trees [@lavalle1998], potential fields [@khatib1986] and velocity obstacles [@fiorini1998; @vandenberg2011], then decide how each vehicle moves. These methods work well when the world is known and changes slowly. When targets move and obstacles are only seen through onboard sensors, the plan has to be recomputed often, and the interaction between the two decisions is lost because each module sees only its own part of the problem [@aggarwal2020].

Deep reinforcement learning (DRL) offers a different route. Instead of programming the behaviour, an agent learns a policy by acting in a simulator and receiving rewards [@sutton2018; @mnih2015]. Multi-agent reinforcement learning (MARL) extends this to teams. Under centralized training with decentralized execution (CTDE), the agents use extra information during training, such as the state of the whole team, but each agent acts only on its own observation once deployed [@lowe2017; @gronauer2022]. Multi-Agent Proximal Policy Optimization (MAPPO), which trains one shared policy with a centralized value function, has become a strong and simple baseline for cooperative tasks [@yu2022].

Recent UAV work has used DRL for single-vehicle path planning [@tang2024; @jarray2025], for large swarms [@zhang2025], for assignment and planning together [@kong2024; @sheng2026] and for collision avoidance between vehicles [@rezaee2026; @yan2025]. Two of these papers are the base papers of this thesis. DA-MAPPO [@sheng2026] places the result of a minimum cost assignment into each drone's observation and updates it at every step, so that the policy always knows its current target. IGAT-MARL [@rezaee2026] builds a sparse conflict graph that links only those aircraft that are on a collision course, and lets each aircraft attend to its conflicting neighbours with graph attention. The first paper addresses assignment and the second addresses collision avoidance between vehicles. Neither handles both, and both use a fixed weighting between the parts of their reward.

## Problem Statement {#sec:problem}

In multi-UAV missions with moving targets, mission success depends on correct target assignment and on safe flight through shared airspace at the same time. When the two are optimized separately, drones can be sent to conflicting locations, their paths can cross, and avoidance manoeuvres can pull them away from their targets, which delays the mission or causes collisions. Learning-based methods that combine the two still trade mission progress against safety with a reward weight that is fixed before training and stays the same in every situation, although the right balance is clearly different when a collision is one step away than when the nearest obstacle is far.

The problem addressed in this thesis is therefore twofold: to build one multi-agent policy that performs dynamic target assignment and collision avoidance together, and to replace the fixed balance between mission and safety with a weight that depends on the current situation and is learned during training.

## Research Objectives {#sec:objectives}

The objectives follow the approved synopsis.

1. To design and implement a Priority Arbitration Head (PAH), a small network that sets the weight between the mission objective and the safety objective at each decision step from the time to collision, the distance to the assigned target and the number of conflicting neighbours, inside a unified MAPPO framework whose observation contains a Hungarian target assignment and conflict graph information, in a two-dimensional environment.
2. To test the framework with different numbers of drones and to see whether its performance degrades as the number of simultaneous assignment and conflict interactions grows.
3. To carry out controlled comparisons that isolate the contribution of each component, the conflict graph, the Hungarian assignment and the PAH, and in particular to compare the learned weight with a fixed weight, in terms of mission success and collisions.

## Research Questions {#sec:questions}

The objectives lead to the following questions. The first was written down as the primary question before the final training runs started.

1. With eight drones, does MAPPO with a learned PAH weight achieve a higher mission success rate than the same agent with a fixed weight of 0.5?
2. Is the learned weight better than a simple hand-coded rule that lowers the weight as a collision comes closer?
3. How much do the conflict graph observation, the separate safety value estimate and the real-time assignment each contribute?
4. How does the framework compare with the methods of the base papers when all of them are trained and tested in the same environment, and does its advantage hold when the obstacle density, the number of drones, the target motion and the sensor noise change?

## Significance {#sec:significance}

### Scientific Significance

The thesis contributes to the question of how a multi-objective reinforcement learning agent should weigh its objectives. Most work fixes the weights [@roijers2013; @hayes2022], and safe reinforcement learning usually turns safety into a constraint with its own multiplier [@altman1999; @achiam2017]. This thesis studies a third option, a state-dependent weight between two advantage estimates, and reports a negative finding along the way: when such a weight is trained through the same policy gradient as the actor, the gradient pushes it towards the mission exactly when danger is highest. The thesis shows why this happens and gives a simple alternative that learns the weight from observed risk.

The thesis also reports its experiments in a way that can be checked. All methods share one environment, one training budget and one set of settings; each method is trained with ten seeds; every trained model is tested on the same 200 episodes; and the main comparison was fixed before the final training. Reporting practices of this kind are known to matter in deep reinforcement learning, where results can change a lot between seeds [@henderson2018; @agarwal2021].

### Practical Significance

A unified policy is simpler to deploy than a chain of separate planners, because each drone only runs one small network on its own observation. The PAH is used during training only, so it adds no computation when the drones fly; the measured decision time of the trained policy is about 0.05 milliseconds per step for the whole swarm on a laptop processor. The base-paper experiments that were repeated here, with more obstacles, more or fewer drones and noisy range readings, give an indication of how the policy behaves outside the conditions it was trained in.

## Scope of the Research {#sec:scope}

The work is carried out in simulation. The environment is two-dimensional: drones are point masses that set their velocity directly, obstacles are static discs, and each drone has one target that moves at constant speed and bounces off walls and obstacles. Communication between drones is assumed to be reliable, and the drones do not exchange messages beyond what is encoded in their observations. The thesis does not study three-dimensional flight dynamics, wind, battery limits or real hardware. Training uses the same small networks and the same budget for every method, chosen once on a plain MAPPO baseline and then kept fixed, rather than tuning each method separately.

## Contributions {#sec:contributions}

The main contributions of this thesis are the following.

1. A unified MAPPO framework for joint dynamic target assignment and collision avoidance, in which each drone observes its current Hungarian assignment, its conflict graph neighbours and a 24-ray range scan, and the centralized critic estimates mission value and safety value with separate heads.
2. A Priority Arbitration Head that learns the risk of a safety cost from experience and turns it into a state-dependent weight between the mission and safety advantages. With eight drones it improved mission success over a fixed weight by 8.6 percentage points (95% confidence interval 1.7 to 15.4).
3. A finding with its explanation: a weight trained through the policy gradient, as in the first design, is biased against safety, because the gradient with respect to the weight equals the difference between the mission and safety advantages.
4. A comparison with the base papers' methods (MAPPO, IPPO, a two-dimensional DA-MAPPO and an IGAT-style method) trained in the same environment, and a repetition of the base papers' experiments on obstacle density, swarm size, static targets, assignment frequency, loss of separation, sensor noise and decision time.

## Organization of the Thesis {#sec:organization}

@ch:lit reviews the background on reinforcement learning, multi-agent learning, UAV path planning, target assignment, collision avoidance and the weighting of several objectives, and identifies the research gap. @ch:methods describes the problem formulation, the environment, the learning framework, the PAH, the comparison methods and the evaluation protocol, and lists where the work differs from the approved synopsis. @ch:results presents the results: a short preliminary study that motivated the final design, the bias of the first PAH, the main comparison, the comparison with the base papers and the repeated base-paper experiments, followed by a discussion of the findings and their limits. @ch:conclusion concludes the thesis and suggests future work. @app:rmappo explains why one base-paper method, recurrent MAPPO, is not part of the main comparison.
