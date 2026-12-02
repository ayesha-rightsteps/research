"""IEEE-style reference entries. Numbered automatically in order of first citation.
Entries marked VERIFIED were checked against the PDF in bin/ (2026-11-30). The others are standard references
whose details should be checked once more before submission (fact sheet section 7)."""

REFS = {
    # ---- papers in bin/ (VERIFIED from the PDF first page)
    'tang2024': 'J. Tang, Y. Liang, and K. Li, "Dynamic scene path planning of UAVs based on deep reinforcement '
                'learning," *Drones*, vol. 8, no. 2, Art. no. 60, 2024.',
    'kong2024': 'X. Kong, Y. Zhou, Z. Li, and S. Wang, "Multi-UAV simultaneous target assignment and path planning '
                'based on deep reinforcement learning in dynamic multiple obstacles environments," *Frontiers in '
                'Neurorobotics*, vol. 17, Art. no. 1302898, 2024.',
    'jarray2025': 'R. Jarray, I. Zaghbani, and S. Bouallègue, "Dynamic reward-based deep reinforcement learning '
                  'algorithm for UAV path planning in large-scale environments," *Procedia Computer Science*, vol. 270, '
                  'pp. 692-702, 2025.',
    'zhang2025': 'Y. Zhang, M. Ding, Y. Yuan, J. Zhang, Q. Yang, G. Shi, and J. Jiang, "Large-scale UAV swarm path '
                 'planning based on mean-field reinforcement learning," *Chinese Journal of Aeronautics*, vol. 38, no. 9, '
                 'Art. no. 103484, 2025.',
    'poudel2026': 'S. Poudel and S. Moh, "MAML-integrated multi-agent reinforcement learning for adaptive '
                  'coalition-based UAV coordination in disaster scenarios," *Internet of Things*, vol. 37, Art. no. '
                  '101930, 2026.',
    'xu2026': 'Y. Xu, J. Zha, W. Hong, X. Yi, G. Chen, J. Zheng, C.-C. Hsia, and X. Chen, "Scalable UAV multi-hop '
              'networking via multi-agent reinforcement learning with large language models," arXiv:2505.08448, 2026.',
    'wang2025rally': 'Z. Wang, R. Li, S. Li, Y. Xiang, H. Wang, Z. Zhao, and H. Zhang, "RALLY: Role-adaptive LLM-driven '
                     'yoked navigation for agentic UAV swarms," *IEEE Open Journal of Vehicular Technology*, vol. 6, '
                     '2025, doi: 10.1109/OJVT.2025.3610852.',
    'khan2026': 'M. S. Khan, M. J. Khan, M. Sharif, and S. Yasmin, "Beyond single-framework architectures: A systematic '
                'evaluation and hybrid design for scalable multi-agent coordination," *IEEE Access*, vol. 14, 2026, '
                'doi: 10.1109/ACCESS.2026.3683900.',
    'rezaee2026': 'M. R. Rezaee, N. A. W. A. Hamid, M. Hussin, and Z. A. Zukarnain, "Efficient multi-agent deep '
                  'reinforcement learning algorithm for multi UAV collision avoidance," *Applied Soft Computing*, '
                  'vol. 197, Art. no. 115145, 2026.',
    'sheng2026': 'Y. Sheng, X. Xie, H. Liu, and J. Li, "Dynamic target assignment and cooperative decision-making for '
                 'UAV swarms based on multi-agent reinforcement learning," *IEEE Internet of Things Journal*, 2026, '
                 'doi: 10.1109/JIOT.2026.3686066.',
    'govinda2025': 'S. Govinda, B. Brik, and S. Harous, "A survey on deep reinforcement learning applications in '
                   'autonomous systems: Applications, open challenges, and future directions," *IEEE Transactions on '
                   'Intelligent Transportation Systems*, vol. 26, no. 7, pp. 11088-11113, 2025.',
    'shen2026': 'Y. Shen, X. Zhang, Y. Li, and W. Zhang, "Deep reinforcement learning-based adaptive collision '
                'avoidance method for UAV in joint operational airspace," *Defence Technology*, vol. 56, pp. 142-159, '
                '2026.',
    'yan2025': 'C. Yan, C. Wang, H. Zhou, X. Xiang, X. Wang, and L. Shen, "Multi-agent reinforcement learning with '
               'spatial-temporal attention for flocking with collision avoidance of a scalable fixed-wing UAV fleet," '
               '*IEEE Transactions on Intelligent Transportation Systems*, vol. 26, no. 2, pp. 1769-1782, 2025.',

    # ---- standard references (check details once more before submission)
    'mnih2015': 'V. Mnih et al., "Human-level control through deep reinforcement learning," *Nature*, vol. 518, '
                'no. 7540, pp. 529-533, 2015.',
    'vanhasselt2016': 'H. van Hasselt, A. Guez, and D. Silver, "Deep reinforcement learning with double Q-learning," in '
                      '*Proc. AAAI Conf. Artificial Intelligence*, 2016, pp. 2094-2100.',
    'wang2016': 'Z. Wang, T. Schaul, M. Hessel, H. van Hasselt, M. Lanctot, and N. de Freitas, "Dueling network '
                'architectures for deep reinforcement learning," in *Proc. Int. Conf. Machine Learning (ICML)*, 2016, '
                'pp. 1995-2003.',
    'schaul2016': 'T. Schaul, J. Quan, I. Antonoglou, and D. Silver, "Prioritized experience replay," in *Proc. Int. '
                  'Conf. Learning Representations (ICLR)*, 2016.',
    'schulman2017': 'J. Schulman, F. Wolski, P. Dhariwal, A. Radford, and O. Klimov, "Proximal policy optimization '
                    'algorithms," arXiv:1707.06347, 2017.',
    'schulman2016': 'J. Schulman, P. Moritz, S. Levine, M. Jordan, and P. Abbeel, "High-dimensional continuous control '
                    'using generalized advantage estimation," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2016.',
    'fujimoto2018': 'S. Fujimoto, H. van Hoof, and D. Meger, "Addressing function approximation error in actor-critic '
                    'methods," in *Proc. Int. Conf. Machine Learning (ICML)*, 2018, pp. 1587-1596.',
    'lowe2017': 'R. Lowe, Y. Wu, A. Tamar, J. Harb, P. Abbeel, and I. Mordatch, "Multi-agent actor-critic for mixed '
                'cooperative-competitive environments," in *Advances in Neural Information Processing Systems '
                '(NeurIPS)*, 2017, pp. 6379-6390.',
    'rashid2018': 'T. Rashid, M. Samvelyan, C. Schroeder de Witt, G. Farquhar, J. Foerster, and S. Whiteson, "QMIX: '
                  'Monotonic value function factorisation for deep multi-agent reinforcement learning," in *Proc. Int. '
                  'Conf. Machine Learning (ICML)*, 2018, pp. 4295-4304.',
    'sunehag2018': 'P. Sunehag et al., "Value-decomposition networks for cooperative multi-agent learning based on team '
                   'reward," in *Proc. Int. Conf. Autonomous Agents and Multiagent Systems (AAMAS)*, 2018, pp. 2085-2087.',
    'yang2018': 'Y. Yang, R. Luo, M. Li, M. Zhou, W. Zhang, and J. Wang, "Mean field multi-agent reinforcement '
                'learning," in *Proc. Int. Conf. Machine Learning (ICML)*, 2018, pp. 5571-5580.',
    'yu2022': 'C. Yu, A. Velu, E. Vinitsky, J. Gao, Y. Wang, A. Bayen, and Y. Wu, "The surprising effectiveness of PPO '
              'in cooperative multi-agent games," in *Advances in Neural Information Processing Systems (NeurIPS), '
              'Datasets and Benchmarks Track*, 2022.',
    'dewitt2020': 'C. Schroeder de Witt, T. Gupta, D. Makoviichuk, V. Makoviychuk, P. H. S. Torr, M. Sun, and '
                  'S. Whiteson, "Is independent learning all you need in the StarCraft multi-agent challenge?" '
                  'arXiv:2011.09533, 2020.',
    'foerster2018': 'J. Foerster, G. Farquhar, T. Afouras, N. Nardelli, and S. Whiteson, "Counterfactual multi-agent '
                    'policy gradients," in *Proc. AAAI Conf. Artificial Intelligence*, 2018, pp. 2974-2982.',
    'oliehoek2016': 'F. A. Oliehoek and C. Amato, *A Concise Introduction to Decentralized POMDPs*. Cham, Switzerland: '
                    'Springer, 2016.',
    'gronauer2022': 'A. Gronauer and K. Diepold, "Multi-agent deep reinforcement learning: A survey," *Artificial '
                    'Intelligence Review*, vol. 55, no. 2, pp. 895-943, 2022.',
    'aggarwal2020': 'S. Aggarwal and N. Kumar, "Path planning techniques for unmanned aerial vehicles: A review, '
                    'solutions, and challenges," *Computer Communications*, vol. 149, pp. 270-299, 2020.',
    'sutton2018': 'R. S. Sutton and A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed. Cambridge, MA, USA: '
                  'MIT Press, 2018.',
    'kuhn1955': 'H. W. Kuhn, "The Hungarian method for the assignment problem," *Naval Research Logistics Quarterly*, '
                'vol. 2, no. 1-2, pp. 83-97, 1955.',
    'munkres1957': 'J. Munkres, "Algorithms for the assignment and transportation problems," *Journal of the Society '
                   'for Industrial and Applied Mathematics*, vol. 5, no. 1, pp. 32-38, 1957.',
    'gerkey2004': 'B. P. Gerkey and M. J. Matarić, "A formal analysis and taxonomy of task allocation in multi-robot '
                  'systems," *The International Journal of Robotics Research*, vol. 23, no. 9, pp. 939-954, 2004.',
    'choi2009': 'H.-L. Choi, L. Brunet, and J. P. How, "Consensus-based decentralized auctions for robust task '
                'allocation," *IEEE Transactions on Robotics*, vol. 25, no. 4, pp. 912-926, 2009.',
    'fiorini1998': 'P. Fiorini and Z. Shiller, "Motion planning in dynamic environments using velocity obstacles," '
                   '*The International Journal of Robotics Research*, vol. 17, no. 7, pp. 760-772, 1998.',
    'vandenberg2011': 'J. van den Berg, S. J. Guy, M. Lin, and D. Manocha, "Reciprocal n-body collision avoidance," in '
                      '*Robotics Research*, Springer Tracts in Advanced Robotics, vol. 70. Berlin, Germany: Springer, '
                      '2011, pp. 3-19.',
    'khatib1986': 'O. Khatib, "Real-time obstacle avoidance for manipulators and mobile robots," *The International '
                  'Journal of Robotics Research*, vol. 5, no. 1, pp. 90-98, 1986.',
    'hart1968': 'P. E. Hart, N. J. Nilsson, and B. Raphael, "A formal basis for the heuristic determination of minimum '
                'cost paths," *IEEE Transactions on Systems Science and Cybernetics*, vol. 4, no. 2, pp. 100-107, 1968.',
    'lavalle1998': 'S. M. LaValle, "Rapidly-exploring random trees: A new tool for path planning," Iowa State '
                   'University, Ames, IA, USA, Tech. Rep. TR 98-11, 1998.',
    'velickovic2018': 'P. Veličković, G. Cucurull, A. Casanova, A. Romero, P. Liò, and Y. Bengio, "Graph attention '
                      'networks," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2018.',
    'cho2014': 'K. Cho et al., "Learning phrase representations using RNN encoder-decoder for statistical machine '
               'translation," in *Proc. Conf. Empirical Methods in Natural Language Processing (EMNLP)*, 2014, '
               'pp. 1724-1734.',
    'kingma2015': 'D. P. Kingma and J. Ba, "Adam: A method for stochastic optimization," in *Proc. Int. Conf. Learning '
                  'Representations (ICLR)*, 2015.',
    'welch1947': 'B. L. Welch, "The generalization of \'Student\'s\' problem when several different population variances '
                 'are involved," *Biometrika*, vol. 34, no. 1-2, pp. 28-35, 1947.',
    'altman1999': 'E. Altman, *Constrained Markov Decision Processes*. Boca Raton, FL, USA: Chapman and Hall/CRC, 1999.',
    'achiam2017': 'J. Achiam, D. Held, A. Tamar, and P. Abbeel, "Constrained policy optimization," in *Proc. Int. Conf. '
                  'Machine Learning (ICML)*, 2017, pp. 22-31.',
    'garcia2015': 'J. García and F. Fernández, "A comprehensive survey on safe reinforcement learning," *Journal of '
                  'Machine Learning Research*, vol. 16, no. 42, pp. 1437-1480, 2015.',
    'roijers2013': 'D. M. Roijers, P. Vamplew, S. Whiteson, and R. Dazeley, "A survey of multi-objective sequential '
                   'decision-making," *Journal of Artificial Intelligence Research*, vol. 48, pp. 67-113, 2013.',
    'hayes2022': 'C. F. Hayes et al., "A practical guide to multi-objective reinforcement learning and planning," '
                 '*Autonomous Agents and Multi-Agent Systems*, vol. 36, no. 1, Art. no. 26, 2022.',
    'ng1999': 'A. Y. Ng, D. Harada, and S. Russell, "Policy invariance under reward transformations: Theory and '
              'application to reward shaping," in *Proc. Int. Conf. Machine Learning (ICML)*, 1999, pp. 278-287.',
    'henderson2018': 'P. Henderson, R. Islam, P. Bachman, J. Pineau, D. Precup, and D. Meger, "Deep reinforcement '
                     'learning that matters," in *Proc. AAAI Conf. Artificial Intelligence*, 2018, pp. 3207-3214.',
    'agarwal2021': 'R. Agarwal, M. Schwarzer, P. S. Castro, A. Courville, and M. G. Bellemare, "Deep reinforcement '
                   'learning at the edge of the statistical precipice," in *Advances in Neural Information Processing '
                   'Systems (NeurIPS)*, 2021, pp. 29304-29320.',
    'bengio2009': 'Y. Bengio, J. Louradour, R. Collobert, and J. Weston, "Curriculum learning," in *Proc. Int. Conf. '
                  'Machine Learning (ICML)*, 2009, pp. 41-48.',
    # ---- added for v4 (standard references; check details once more before submission)
    'hayat2016': 'S. Hayat, E. Yanmaz, and R. Muzaffar, "Survey on unmanned aerial vehicle networks for civil '
                 'applications: A communications viewpoint," *IEEE Communications Surveys & Tutorials*, vol. 18, '
                 'no. 4, pp. 2624-2661, 2016.',
    'shakhatreh2019': 'H. Shakhatreh et al., "Unmanned aerial vehicles (UAVs): A survey on civil applications and key '
                      'research challenges," *IEEE Access*, vol. 7, pp. 48572-48634, 2019.',
    'erdelj2017': 'M. Erdelj, E. Natalizio, K. R. Chowdhury, and I. F. Akyildiz, "Help from the sky: Leveraging UAVs '
                  'for disaster management," *IEEE Pervasive Computing*, vol. 16, no. 1, pp. 24-32, 2017.',
    'chung2018': 'S.-J. Chung, A. A. Paranjape, P. Dames, S. Shen, and V. Kumar, "A survey on aerial swarm robotics," '
                 '*IEEE Transactions on Robotics*, vol. 34, no. 4, pp. 837-855, 2018.',
    'bellman1957': 'R. Bellman, *Dynamic Programming*. Princeton, NJ, USA: Princeton University Press, 1957.',
    'puterman1994': 'M. L. Puterman, *Markov Decision Processes: Discrete Stochastic Dynamic Programming*. New York, '
                    'NY, USA: Wiley, 1994.',
    'kaelbling1998': 'L. P. Kaelbling, M. L. Littman, and A. R. Cassandra, "Planning and acting in partially observable '
                     'stochastic domains," *Artificial Intelligence*, vol. 101, no. 1-2, pp. 99-134, 1998.',
    'bernstein2002': 'D. S. Bernstein, R. Givan, N. Immerman, and S. Zilberstein, "The complexity of decentralized '
                     'control of Markov decision processes," *Mathematics of Operations Research*, vol. 27, no. 4, '
                     'pp. 819-840, 2002.',
    'watkins1992': 'C. J. C. H. Watkins and P. Dayan, "Q-learning," *Machine Learning*, vol. 8, no. 3-4, pp. 279-292, '
                   '1992.',
    'williams1992': 'R. J. Williams, "Simple statistical gradient-following algorithms for connectionist reinforcement '
                    'learning," *Machine Learning*, vol. 8, no. 3-4, pp. 229-256, 1992.',
    'konda2000': 'V. R. Konda and J. N. Tsitsiklis, "Actor-critic algorithms," in *Advances in Neural Information '
                 'Processing Systems (NIPS)*, vol. 12, 2000, pp. 1008-1014.',
    'schulman2015': 'J. Schulman, S. Levine, P. Abbeel, M. Jordan, and P. Moritz, "Trust region policy optimization," '
                    'in *Proc. Int. Conf. Machine Learning (ICML)*, 2015, pp. 1889-1897.',
    'mnih2016': 'V. Mnih et al., "Asynchronous methods for deep reinforcement learning," in *Proc. Int. Conf. Machine '
                'Learning (ICML)*, 2016, pp. 1928-1937.',
    'lillicrap2016': 'T. P. Lillicrap et al., "Continuous control with deep reinforcement learning," in *Proc. Int. '
                     'Conf. Learning Representations (ICLR)*, 2016.',
    'engstrom2020': 'L. Engstrom et al., "Implementation matters in deep policy gradients: A case study on PPO and '
                    'TRPO," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2020.',
    'andrychowicz2021': 'M. Andrychowicz et al., "What matters in on-policy reinforcement learning? A large-scale '
                        'empirical study," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2021.',
    'tan1993': 'M. Tan, "Multi-agent reinforcement learning: Independent vs. cooperative agents," in *Proc. Int. Conf. '
               'Machine Learning (ICML)*, 1993, pp. 330-337.',
    'busoniu2008': 'L. Buşoniu, R. Babuška, and B. De Schutter, "A comprehensive survey of multiagent reinforcement '
                   'learning," *IEEE Transactions on Systems, Man, and Cybernetics, Part C*, vol. 38, no. 2, '
                   'pp. 156-172, 2008.',
    'claus1998': 'C. Claus and C. Boutilier, "The dynamics of reinforcement learning in cooperative multiagent '
                 'systems," in *Proc. AAAI Conf. Artificial Intelligence*, 1998, pp. 746-752.',
    'burkard2009': 'R. Burkard, M. Dell\'Amico, and S. Martello, *Assignment Problems*. Philadelphia, PA, USA: SIAM, '
                   '2009.',
    'kuchar2000': 'J. K. Kuchar and L. C. Yang, "A review of conflict detection and resolution modeling methods," '
                  '*IEEE Transactions on Intelligent Transportation Systems*, vol. 1, no. 4, pp. 179-189, 2000.',
    'hoy2015': 'M. Hoy, A. S. Matveev, and A. V. Savkin, "Algorithms for collision-free navigation of mobile robots in '
               'complex cluttered environments: A survey," *Robotica*, vol. 33, no. 3, pp. 463-497, 2015.',
    'chen2017': 'Y. F. Chen, M. Liu, M. Everett, and J. P. How, "Decentralized non-communicating multiagent collision '
                'avoidance with deep reinforcement learning," in *Proc. IEEE Int. Conf. Robotics and Automation '
                '(ICRA)*, 2017, pp. 285-292.',
    'long2018': 'P. Long, T. Fan, X. Liao, W. Liu, H. Zhang, and J. Pan, "Towards optimally decentralized multi-robot '
                'collision avoidance via deep reinforcement learning," in *Proc. IEEE Int. Conf. Robotics and '
                'Automation (ICRA)*, 2018, pp. 6252-6259.',
    'everett2018': 'M. Everett, Y. F. Chen, and J. P. How, "Motion planning among dynamic, decision-making agents with '
                   'deep reinforcement learning," in *Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS)*, '
                   '2018, pp. 3052-3059.',
    'vanmoffaert2014': 'K. Van Moffaert and A. Nowé, "Multi-objective reinforcement learning using sets of Pareto '
                       'dominating policies," *Journal of Machine Learning Research*, vol. 15, pp. 3483-3512, 2014.',
    'abels2019': 'A. Abels, D. M. Roijers, T. Lenaerts, A. Nowé, and D. Steckelmacher, "Dynamic weights in '
                 'multi-objective deep reinforcement learning," in *Proc. Int. Conf. Machine Learning (ICML)*, 2019, '
                 'pp. 11-20.',
    'narvekar2020': 'S. Narvekar, B. Peng, M. Leonetti, J. Sinapov, M. E. Taylor, and P. Stone, "Curriculum learning '
                    'for reinforcement learning domains: A framework and survey," *Journal of Machine Learning '
                    'Research*, vol. 21, no. 181, pp. 1-50, 2020.',
    'ba2016': 'J. L. Ba, J. R. Kiros, and G. E. Hinton, "Layer normalization," arXiv:1607.06450, 2016.',
    'he2016': 'K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image recognition," in *Proc. IEEE '
              'Conf. Computer Vision and Pattern Recognition (CVPR)*, 2016, pp. 770-778.',
}
