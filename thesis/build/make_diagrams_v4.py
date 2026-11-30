"""
make_diagrams.py -- the framework diagram of Chapter 3 (thesis/output/figures/framework.png).
Drawn with matplotlib so that it uses the thesis font and can be regenerated.
Every element matches Chapter 3: the execution loop (assignment, conflict graph, range sensor, 50-number
observation, shared actor) and the training-only part (two-head critic, GAE per reward stream, PAH with its three
inputs and its risk target, mixed advantage, PPO update).
Run: sandbox/venv/bin/python3 thesis/build/make_diagrams.py
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'output', 'figures_v4'))
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': 'Times New Roman', 'mathtext.fontset': 'stix'})

# print style: drawn at the printed width (5.8 in); the layout below is in units of a 10.4-unit-wide canvas
K = 5.8 / 10.4                                     # inches per layout unit
FS = 0.7                                           # font scale: 10.5 in the layout is about 7.4 pt on paper
BLUE, EXEC, TRAIN, WORLD, INK = '#D6E4F0', '#FFFFFF', '#F2F2F2', '#FFFFFF', '#222222'
EXEC_EC, TRAIN_EC = INK, INK
_text = plt.Axes.text
plt.Axes.text = lambda self, *a, **k: _text(self, *a, **dict(k, fontsize=k.get('fontsize', 10) * FS))


def box(ax, x, y, w, h, title, body='', fc=EXEC, ec=EXEC_EC, size=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.05', fc=fc, ec=ec,
                                lw=1.0 if fc == BLUE else 0.6, zorder=2))
    col = 'black'
    if body:
        nb = body.count('\n') + 1
        L = size * FS * 1.42 / 72 / K              # one line of text in layout units
        cy = y + h / 2
        ax.text(x + w / 2, cy + nb * L / 2, title, ha='center', va='center', fontsize=size, weight='normal',
                color=col, zorder=3)
        ax.text(x + w / 2, cy - L / 2, body, ha='center', va='center', fontsize=size - 1.2, color=col,
                zorder=3, linespacing=1.42)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha='center', va='center', fontsize=size, weight='normal', color=col,
                zorder=3)


def arrow(ax, pts, ls='-', color=INK, lw=0.7):
    """Orthogonal arrow through the points; the head is on the last segment."""
    for (x1, y1), (x2, y2) in zip(pts[:-2], pts[1:-1]):
        ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=ls, zorder=1, solid_capstyle='butt')
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle='-|>', mutation_scale=7, lw=lw, color=color,
                                 linestyle=ls, shrinkA=0, shrinkB=1, zorder=1))


def label(ax, x, y, s, ha='center', va='center', size=9.5):
    ax.text(x, y, s, ha=ha, va=va, fontsize=size, style='italic', color=INK, zorder=4,
            bbox=dict(boxstyle='round,pad=0.12', fc='white', ec='none'))


fig, ax = plt.subplots(figsize=(10.4 * K, 6.9 * K))
ax.set_xlim(0, 10.4); ax.set_ylim(0, 6.9); ax.axis('off')

# ------------------------------------------------------------------------------------------ execution
ax.add_patch(FancyBboxPatch((0.02, 3.62), 10.36, 3.22, boxstyle='round,pad=0,rounding_size=0.12', fc='none',
                            ec='#888888', lw=0.6, ls=(0, (4, 3)), zorder=0))
ax.text(0.15, 6.62, 'Execution: every drone, every step (also used during training)', fontsize=11, weight='bold',
        va='center')
box(ax, 0.15, 4.0, 1.75, 1.9, '2D world', '500 × 500\nN drones\nmoving targets\nobstacle discs', fc=WORLD,
    ec='#9A9A96')
box(ax, 2.35, 5.3, 2.1, 0.75, 'Hungarian assignment', 'target of each drone', size=10)
box(ax, 2.35, 4.45, 2.1, 0.75, 'Conflict graph', 'TCPA and DCPA', size=10)
box(ax, 2.35, 3.8, 2.1, 0.55, 'Range sensor, 24 rays', size=10)
box(ax, 4.9, 4.0, 1.5, 1.9, 'Observation', r'of drone $i$' '\n50 numbers', size=10.5)
box(ax, 6.85, 4.35, 1.55, 1.2, 'Shared actor', r'$\pi_\theta$, 2 × 64', fc=BLUE, ec=BLUE)
box(ax, 8.85, 4.45, 1.4, 1.0, 'Velocity', r'$a_i = (v_x, v_y)$', fc=WORLD, ec='#9A9A96')
for y in (5.675, 4.825, 4.075):
    arrow(ax, [(1.9, y), (2.35, y)])
    arrow(ax, [(4.45, y), (4.9, y)])
arrow(ax, [(6.4, 4.95), (6.85, 4.95)])
arrow(ax, [(8.4, 4.95), (8.85, 4.95)])
arrow(ax, [(9.55, 5.45), (9.55, 6.3), (1.0, 6.3), (1.0, 5.9)])
label(ax, 5.3, 6.3, r'next state; rewards $r^{m}_i$ (mission) and $r^{s}_i$ (safety)')

# ------------------------------------------------------------------------------------------ training
ax.text(1.4, 3.3, 'Training only: centralized, not needed in flight', fontsize=11, weight='bold', va='center')
box(ax, 0.15, 1.75, 1.9, 1.25, 'Centralized critic', 'all observations\n' r'heads $V^{m}$ and $V^{s}$',
    fc=TRAIN, ec=TRAIN_EC)
box(ax, 2.5, 1.75, 1.9, 1.25, 'GAE per reward', r'$\hat{A}{}^{m}$ and $\hat{A}{}^{s}$' '\neach z-normalised',
    fc=TRAIN, ec=TRAIN_EC)
box(ax, 4.85, 1.75, 2.45, 1.25, 'Mixed advantage',
    r'$\tilde{A} = \alpha\, z(\hat{A}{}^{m}) + (1-\alpha)\, z(\hat{A}{}^{s})$', fc=TRAIN, ec=TRAIN_EC, size=10.5)
box(ax, 7.75, 1.75, 2.5, 1.25, 'PPO update', 'clipped objective\nupdates the actor', fc=TRAIN, ec=TRAIN_EC)
box(ax, 0.15, 0.05, 1.9, 1.4, 'PAH inputs', r'hazard time $\tau$' '\n' r'target distance $d$' '\n' r'conflict count $n$',
    fc=EXEC, ec=EXEC_EC, size=10)
box(ax, 4.85, 0.2, 2.45, 1.1, 'PAH', r'3 → 32 → 1, risk $p$' '\n' r'$\alpha = 0.9 - 0.8\,p$', fc=BLUE, ec=BLUE)
arrow(ax, [(2.05, 2.375), (2.5, 2.375)])
arrow(ax, [(4.4, 2.375), (4.85, 2.375)])
arrow(ax, [(7.3, 2.375), (7.75, 2.375)])
arrow(ax, [(6.075, 1.3), (6.075, 1.75)])
label(ax, 6.25, 1.52, r'$\alpha$', ha='left')
arrow(ax, [(2.05, 0.5), (4.85, 0.5)])
arrow(ax, [(3.45, 1.75), (3.45, 1.0), (4.85, 1.0)], ls=(0, (4, 2.5)))
label(ax, 3.45, 1.32, r'risk target from $R^{s}$')
# rewards and observations feed the critic; the update trains the actor
arrow(ax, [(1.1, 4.0), (1.1, 3.0)])
label(ax, 0.6, 3.45, 'rewards,\nobservations', size=8.5)
arrow(ax, [(9.0, 3.0), (9.0, 3.85), (7.625, 3.85), (7.625, 4.35)])
label(ax, 9.05, 3.45, 'trains', ha='left')

fig.savefig(os.path.join(OUT, 'framework.png'), dpi=400, bbox_inches='tight', facecolor='white')
print('wrote framework.png')
