"""
make_diagrams_v1.py -- the v1 framework diagram (as in Thesis_v1), with the thesis terminology:
"per drone" -> "per UAV", "24-ray range sensor" -> "24-beam LiDAR", "obstacle discs" -> "circular obstacles".
Writes thesis/output/figures_v1/framework.png.
Run: sandbox/venv/bin/python3 thesis/build/make_diagrams_v1.py
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'output', 'figures_v1'))
os.makedirs(OUT, exist_ok=True)
plt.rcParams['font.family'] = 'Times New Roman'

BLUE, LIGHT, GREY, ORANGE = '#2A78D4', '#DCE9F8', '#EFEFEF', '#FBE3D3'


def box(ax, x, y, w, h, text, fc, ec='#333333', bold=False, size=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.06', fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=size, weight='bold' if bold else 'normal',
            linespacing=1.25, color='white' if fc == BLUE else 'black')


def arrow(ax, x1, y1, x2, y2, style='-|>', ls='-'):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=12, lw=1.0, color='#333333',
                                 linestyle=ls, shrinkA=2, shrinkB=2))


fig, ax = plt.subplots(figsize=(10, 5.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis('off')

# execution row
ax.text(0.05, 5.2, 'Execution and training', fontsize=11, weight='bold')
box(ax, 0.1, 3.2, 1.7, 1.6, '2D world\nmoving targets\ncircular obstacles', GREY)
box(ax, 2.3, 4.35, 2.0, 0.6, 'Hungarian assignment\n(every step)', LIGHT)
box(ax, 2.3, 3.6, 2.0, 0.6, 'Conflict graph\n(TCPA, DCPA)', LIGHT)
box(ax, 2.3, 2.85, 2.0, 0.6, '24-beam LiDAR', LIGHT)
box(ax, 4.8, 3.2, 1.5, 1.6, 'Observation\nper UAV\n(50 values)', LIGHT)
box(ax, 6.8, 3.4, 1.4, 1.2, 'Shared actor\n(MAPPO)', BLUE, bold=True)
box(ax, 8.6, 3.5, 1.3, 1.0, 'Velocity\ncommand', GREY)
for y in (4.65, 3.9, 3.15):
    arrow(ax, 1.8, 4.0, 2.3, y)
    arrow(ax, 4.3, y, 4.8, 4.0)
arrow(ax, 6.3, 4.0, 6.8, 4.0)
arrow(ax, 8.2, 4.0, 8.6, 4.0)
arrow(ax, 9.25, 3.5, 9.25, 2.62, style='-')
ax.annotate('', xy=(0.95, 3.2), xytext=(9.25, 2.62), arrowprops=dict(arrowstyle='-|>', color='#333333', lw=1.0,
            connectionstyle='angle,angleA=180,angleB=90,rad=0'))
ax.text(5.6, 2.68, 'next state', fontsize=9.5, ha='center', style='italic')

# training row
ax.plot([0.05, 9.95], [2.4, 2.4], color='#999999', lw=0.8, ls=(0, (4, 3)))
ax.text(0.05, 2.15, 'Training only', fontsize=11, weight='bold')
box(ax, 0.1, 0.3, 1.9, 1.5, 'Centralized critic\ntwo value heads:\nmission and safety', ORANGE)
box(ax, 2.5, 0.55, 1.7, 1.0, 'Advantages\nA mission, A safety', ORANGE)
box(ax, 4.7, 0.3, 1.9, 1.5, 'PAH\n(τ, d, n) to risk p\nα = 0.9 to 0.1', BLUE, bold=True)
box(ax, 7.1, 0.3, 2.8, 1.5, 'Actor update\nα · A mission\n+ (1 − α) · A safety', ORANGE)
arrow(ax, 2.0, 1.05, 2.5, 1.05)
arrow(ax, 4.2, 1.05, 4.7, 1.05)
arrow(ax, 6.6, 1.05, 7.1, 1.05)
arrow(ax, 7.5, 1.8, 7.5, 3.4)
ax.text(7.6, 2.0, 'trains', fontsize=9.5, style='italic')
fig.savefig(os.path.join(OUT, 'framework.png'), dpi=300, bbox_inches='tight', facecolor='white')
print('wrote framework.png')
