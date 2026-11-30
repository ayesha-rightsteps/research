"""
make_env_figure.py -- the simulation environment figure of Chapter 3 (thesis/output/figures/env_scene.png).

Everything drawn is real: the Stage 3 environment (env_v4, 8 drones, 20 discs, the final settings) and the
trained MAPPO + PAH model of seed 42, run deterministically on the first evaluation seed (7001). The figure
shows one moment of one test episode:
  (a) the whole 500 x 500 world: paths flown so far, current positions, targets with their motion, assignment;
  (b) a close view of one drone: the 24 range sensor rays, the safety zone, the disc collision boundary,
      its velocity, any conflict edge, and the three PAH inputs with the weight the PAH gives in that state.
Run: sandbox/venv/bin/python3 thesis/build/make_env_figure.py [episode step drone]
"""
import os, sys, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, ConnectionPatch
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
V4 = os.path.join(ROOT, 'sandbox', 'code', 'notebooks', 'v4')
RUN = os.path.join(V4, '02-redesign', 'runs', 'stage3', 'mappo-pah', 'seed-42')
OUT = os.path.join(ROOT, 'thesis', 'output', 'figures_v3')
sys.path.insert(0, os.path.join(V4, 'common'))
import env_v4 as E
import mappo_v4 as M
import torch
torch.set_num_threads(1)

plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 10, 'mathtext.fontset': 'stix'})
BLUE, ORANGE, DISC, INK, RED, GREEN = '#0072B2', '#D55E00', '#9A9A9A', '#222222', '#B2182B', '#009E73'
FLOOR = '#F7F7F5'


def run_episode(episode, step):
    """Play the trained model; return the env at `step` of `episode` plus the history up to it."""
    c = json.load(open(os.path.join(RUN, 'config.json')))
    env = E.MultiUAVEnvV4(n_drones=8, n_obstacles=20, world_size=c['world_size'], max_speed=c['max_speed'],
                          max_steps=c['max_steps'], collision_radius=c['collision_radius'],
                          target_radius=c['target_radius'], success_bonus=0.0, target_speed=c['target_speed'],
                          seed=7001, safety_danger_radius=c['safety_danger_radius'],
                          collision_penalty=c['collision_penalty'])
    agent = M.Agent(n_drones=8, obs_dim=env.obs_dim, **M.METHODS['mappo-pah'])
    agent.load(os.path.join(RUN, 'final_model.pt'))
    for _ in range(episode):                       # earlier episodes, so the layout is that of the test set
        o, done = env.reset(), False
        while not done:
            a, _, _ = agent.get_actions(o, deterministic=True, values=False)
            o, _, te, tr, _ = env.step(a)
            done = te or tr
    o = env.reset()
    hist_d, hist_t = [env.drone_pos.copy()], [env.target_pos.copy()]
    info = None
    for _ in range(step):
        a, _, _ = agent.get_actions(o, deterministic=True, values=False)
        o, _, te, tr, info = env.step(a)
        hist_d.append(env.drone_pos.copy()); hist_t.append(env.target_pos.copy())
        if te or tr:
            break
    return env, agent, np.array(hist_d), np.array(hist_t), info


def arrow(ax, p, v, color, scale, lw=1.3, ms=9, z=8):
    ax.add_patch(FancyArrowPatch(p, p + scale * np.asarray(v), arrowstyle='-|>', mutation_scale=ms, lw=lw,
                                 color=color, zorder=z, shrinkA=0, shrinkB=0))


def draw(episode=10, step=22, focus=None):
    env, agent, hd, ht, info = run_episode(episode, step)
    n, W, R = env.n, env.W, E.RAY_RANGE
    tau = info['pah_inputs']['tau']; dt = info['pah_inputs']['d_target']; nc = info['pah_inputs']['n_conflict']
    alpha = agent.compute_alpha(tau, dt, nc)
    arrived = np.array([np.linalg.norm(env.drone_pos[i] - env.target_pos[env.assignment[i]]) <= env.tgt_r
                        for i in range(n)])
    if focus is None:                              # the flying drone in the most danger, away from the walls
        ok = [i for i in range(n) if not arrived[i] and 110 < env.drone_pos[i][0] < W - 110
              and 110 < env.drone_pos[i][1] < W - 110]
        focus = min(ok, key=lambda i: (tau[i], -nc[i]))

    fig = plt.figure(figsize=(11.2, 5.9))
    axa = fig.add_axes([0.035, 0.13, 0.46, 0.82])
    axb = fig.add_axes([0.545, 0.13, 0.44, 0.82])

    # ------------------------------------------------------------------ (a) the whole world
    ax = axa
    ax.add_patch(Rectangle((0, 0), W, W, fc=FLOOR, ec=INK, lw=1.2, zorder=0))
    for cpos in env.obstacle_pos:
        ax.add_patch(Circle(cpos, env.obs_r, fc=DISC, ec='white', lw=0.6, zorder=2))
    for i in range(n):
        ax.plot(ht[:, i, 0], ht[:, i, 1], color=ORANGE, lw=1.0, ls=(0, (1, 1.5)), zorder=3)
        ax.plot(hd[:, i, 0], hd[:, i, 1], color=BLUE, lw=1.3, alpha=0.75, zorder=3, solid_capstyle='round')
        ax.plot(*hd[0, i], 'o', ms=4.5, mfc='white', mec=BLUE, mew=1.0, zorder=4)
    for i in range(n):
        j = env.assignment[i]
        t, p = env.target_pos[j], env.drone_pos[i]
        ax.plot([p[0], t[0]], [p[1], t[1]], color=INK, lw=0.8, ls=(0, (3, 2.5)), alpha=0.55, zorder=3)
        ax.add_patch(Circle(t, env.tgt_r, fc='none', ec=ORANGE, lw=0.6, alpha=0.6, zorder=3))
        arrow(ax, t, env.target_vel[j], ORANGE, 14, lw=1.0, ms=7, z=5)
        ax.plot(*t, 'D', ms=7.5, color=ORANGE, mec='white', mew=0.8, zorder=6)
    for i in range(n):
        p = env.drone_pos[i]
        ax.plot(*p, 'o', ms=14, color=BLUE, mec='white', mew=1.0, zorder=7)
        ax.text(p[0], p[1], str(i + 1), ha='center', va='center', fontsize=9, color='white', weight='bold',
                zorder=8)
    zw = 112
    fp = env.drone_pos[focus]
    ax.add_patch(Rectangle(fp - zw, 2 * zw, 2 * zw, fc='none', ec=INK, lw=0.9, ls=(0, (4, 2)), zorder=9))
    ax.set_xlim(-6, W + 6); ax.set_ylim(-6, W + 6); ax.set_aspect('equal')
    ax.set_xticks(range(0, 501, 100)); ax.set_yticks(range(0, 501, 100))
    ax.tick_params(length=4, labelsize=12.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel('x (units)', fontsize=13.8); ax.set_ylabel('y (units)', fontsize=13.8, labelpad=2)
    ax.set_title('(a) The world at step %d of a test episode' % step, fontsize=15.9, loc='left')

    # ------------------------------------------------------------------ (b) one drone up close
    ax = axb
    ax.add_patch(Rectangle(fp - zw, 2 * zw, 2 * zw, fc=FLOOR, ec='none', zorder=0))
    for cpos in env.obstacle_pos:
        ax.add_patch(Circle(cpos, env.obs_r + env.col_r, fc='none', ec=RED, lw=0.8, ls=(0, (2, 1.5)), zorder=2))
        ax.add_patch(Circle(cpos, env.obs_r, fc=DISC, ec='white', lw=0.8, zorder=2))
    rays = E.ray_distances(fp.astype(np.float64), env.obstacle_pos.astype(np.float64), env.obs_r, W)
    for ang, dist in zip(np.arange(E.N_RAYS) * 2 * np.pi / E.N_RAYS, rays):
        end = fp + dist * np.array([np.cos(ang), np.sin(ang)])
        hit = dist < R - 1e-6
        ax.plot([fp[0], end[0]], [fp[1], end[1]], color=BLUE, lw=0.9 if hit else 0.7, alpha=0.8 if hit else 0.35,
                zorder=3)
        if hit:
            ax.plot(*end, 'o', ms=3.6, color=RED, zorder=4)
    ax.add_patch(Circle(fp, R, fc='none', ec=BLUE, lw=0.8, ls=(0, (4, 3)), alpha=0.7, zorder=3))
    ax.add_patch(Circle(fp, env.safety_danger_r, fc='#F6C9B8', ec=ORANGE, lw=0.9, alpha=0.55, zorder=3))
    ax.add_patch(Circle(fp, env.col_r, fc=INK, ec='none', zorder=6))
    # conflict edges of the focus drone, and the other drones in view
    for j in range(n):
        if j != focus and env.cg.adj[focus, j]:
            q = env.drone_pos[j]
            ax.plot([fp[0], q[0]], [fp[1], q[1]], color=RED, lw=1.8, zorder=5)
    for j in range(n):
        q = env.drone_pos[j]
        if j != focus and np.all(np.abs(q - fp) < zw):
            ax.plot(*q, 'o', ms=17, color=BLUE, mec='white', mew=1.0, zorder=7)
            ax.text(q[0], q[1], str(j + 1), ha='center', va='center', fontsize=9.5, color='white', weight='bold',
                    zorder=8)
            arrow(ax, q, env.drone_vel[j], BLUE, 6, z=7)
        tq = env.target_pos[env.assignment[j]]
        if np.all(np.abs(tq - fp) < zw):
            ax.plot(*tq, 'D', ms=9, color=ORANGE, mec='white', mew=0.8, zorder=6)
    ax.plot(*fp, 'o', ms=17, color=BLUE, mec='white', mew=1.2, zorder=7)
    ax.text(fp[0], fp[1], str(focus + 1), ha='center', va='center', fontsize=10, color='white', weight='bold',
            zorder=8)
    v = np.asarray(env.drone_vel[focus], dtype=float)
    arrow(ax, fp + 7 * v / (np.linalg.norm(v) + 1e-9), v, INK, 6, lw=1.6, ms=11, z=9)
    # direction to the assigned target (it may be outside the view)
    tg = env.target_pos[env.assignment[focus]]
    dist_t = np.linalg.norm(tg - fp)
    u = (tg - fp) / dist_t
    ax.annotate('', xy=fp + u * min(dist_t - 9, zw - 6), xytext=fp + u * 22,
                arrowprops=dict(arrowstyle='-|>', color=ORANGE, lw=1.1, ls=(0, (3, 2)), mutation_scale=9), zorder=5)

    lab = dict(fontsize=13, color=INK, zorder=10,
               bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.85))
    ax.text(fp[0] + R * np.cos(np.radians(-30)), fp[1] + R * np.sin(np.radians(-30)) - 5,
            'sensor range 100', ha='center', va='top', **lab)
    ax.set_xlim(fp[0] - zw, fp[0] + zw); ax.set_ylim(fp[1] - zw, fp[1] + zw); ax.set_aspect('equal')
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_edgecolor(INK); s.set_linewidth(0.9); s.set_linestyle((0, (4, 2)))
    ax.set_title('(b) Close view of drone %d' % (focus + 1), fontsize=15.9, loc='left')
    txt = ('PAH inputs of drone %d\n'
           r'hazard time $\tau$ = %.1f steps' '\n'
           r'distance to target $d$ = %.0f' '\n'
           r'conflict count $n$ = %d' '\n'
           r'weight $\alpha$ = %.2f') % (focus + 1, tau[focus], dt[focus], nc[focus], alpha[focus])
    ax.text(0.975, 0.975, txt, transform=ax.transAxes, ha='right', va='top', fontsize=13, linespacing=1.45,
            zorder=11, bbox=dict(boxstyle='round,pad=0.45', fc='white', ec='#BBBBBB', lw=0.8))

    fig.add_artist(ConnectionPatch(xyA=(fp[0] + zw, fp[1] + zw), coordsA=axa.transData, xyB=(0, 1),
                                   coordsB=axb.transAxes, color='#888888', lw=0.7, ls=(0, (2, 2))))
    fig.add_artist(ConnectionPatch(xyA=(fp[0] + zw, fp[1] - zw), coordsA=axa.transData, xyB=(0, 0),
                                   coordsB=axb.transAxes, color='#888888', lw=0.7, ls=(0, (2, 2))))

    h = [Line2D([], [], marker='o', ls='', color=BLUE, mec='white', ms=9, label='drone (number)'),
         Line2D([], [], color=BLUE, lw=1.3, alpha=0.75, marker='o', mfc='white', ms=4, label='path flown, from start'),
         Line2D([], [], marker='D', ls='', color=ORANGE, mec='white', ms=7, label='target, arrow = its motion'),
         Line2D([], [], marker='o', ls='', mfc='none', mec=ORANGE, ms=10, label='arrival zone (radius 25)'),
         Line2D([], [], color=INK, lw=0.9, ls=(0, (3, 2.5)), alpha=0.6, label='Hungarian assignment'),
         Line2D([], [], marker='o', ls='', color=DISC, ms=9, label='obstacle disc (radius 12)'),
         Line2D([], [], color=RED, lw=0.9, ls=(0, (2, 1.5)), label='collision boundary of a disc'),
         Line2D([], [], color=BLUE, lw=0.9, label='range sensor ray'),
         Line2D([], [], marker='o', ls='', color=RED, ms=4, label='ray hits a disc'),
         Line2D([], [], marker='o', ls='', mfc='#F6C9B8', mec=ORANGE, ms=10, label='safety zone (radius 20)'),
         Line2D([], [], color=INK, lw=1.6, marker='>', ms=5, label='velocity of the drone'),
         Line2D([], [], color=ORANGE, lw=1.1, ls=(0, (3, 2)), marker='>', ms=4, label='direction to its target')]
    if any(env.cg.adj[focus, j] for j in range(n) if j != focus):
        h.append(Line2D([], [], color=RED, lw=1.8, label='conflict edge'))
    fig.legend(handles=h, loc='lower center', bbox_to_anchor=(0.5, -0.13), ncol=4, frameon=False, fontsize=12.8,
               handletextpad=0.5, columnspacing=1.3, handlelength=2.2)
    path = os.path.join(OUT, 'env_scene.png')
    fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('wrote', os.path.relpath(path, ROOT), '| episode', episode, 'step', step, 'drone', focus + 1,
          '| tau %.2f d %.0f n %d alpha %.2f' % (tau[focus], dt[focus], nc[focus], alpha[focus]),
          '| arrived', int(arrived.sum()))


if __name__ == '__main__':
    args = [int(x) for x in sys.argv[1:]]
    draw(*args[:2], focus=(args[2] - 1) if len(args) > 2 else None)
