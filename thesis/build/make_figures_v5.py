"""
make_figures_v5.py -- result figures built on SciencePlots (base style) and seaborn (the statistical plots).

Same data, same numbers and the same 95% t-intervals as v3 / v4 (the interval is passed to seaborn as a function,
so seaborn does not bootstrap). What is new in v5:
  * base look from SciencePlots ('science' + 'no-latex'), with Times New Roman and the thesis sizes on top;
  * main_success, density, swarm_success, swarm_los, noise, timing are drawn with seaborn (stripplot, pointplot,
    lineplot) from long-format pandas tables;
  * all other figures are the v4 figures (matplotlib), redrawn into the same folder under the same style.
Output: thesis/output/figures_v5/   Run from the repository root:
    python3 thesis/build/make_figures_v5.py      (needs matplotlib, scipy, torch, gymnasium, seaborn, SciencePlots)
"""
import os, sys, shutil, importlib.util
import numpy as np
import pandas as pd
import seaborn as sns
import scienceplots                                              # noqa: F401  (registers the styles)
import matplotlib.pyplot as plt
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('v4', os.path.join(HERE, 'make_figures_v4.py'))
V4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V4)

OUT = os.path.abspath(os.path.join(HERE, '..', 'output', 'figures_v5'))
os.makedirs(OUT, exist_ok=True)
V4.OUT = OUT                                                     # the v4 save() writes here

# base style: SciencePlots first, then the thesis settings (fonts, sizes, thin boxed axes, light grid) on top
plt.style.use(['science', 'no-latex'])
plt.rcParams.update({
    'font.family': 'Times New Roman', 'mathtext.fontset': 'stix', 'font.size': 9, 'axes.labelsize': 9,
    'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'legend.fontsize': 8, 'axes.linewidth': 0.6,
    'axes.grid': True, 'grid.color': V4.GRID, 'grid.linewidth': 0.5, 'axes.axisbelow': True,
    'xtick.top': True, 'ytick.right': False, 'xtick.minor.visible': False, 'ytick.minor.visible': False,
    'legend.frameon': False, 'savefig.dpi': 400, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.03,
    'figure.facecolor': 'white', 'savefig.facecolor': 'white', 'axes.prop_cycle': plt.rcParams['axes.prop_cycle'],
})
sns.set_theme(style='ticks', rc=dict(plt.rcParams))              # keep our rc; seaborn adds its colour handling
plt.rcParams.update({'font.family': 'Times New Roman', 'axes.grid': True, 'xtick.top': True})

S2, S3 = V4.S2, V4.S3
NAME, STYLE, ALL, ORDER, INK = V4.NAME, V4.STYLE, V4.ALL, V4.ORDER, V4.INK
TW = V4.TW
PAL = {NAME[m]: STYLE[m][0] for m in ALL}                         # method name -> colour
MARK = {NAME[m]: STYLE[m][1] for m in ALL}
ev, half, fmt, panel, save = V4.ev, V4.half, V4.fmt, V4.panel, V4.save


def tci(x):
    """95% t-interval of the mean (same interval as v3 / v4), given to seaborn as a function."""
    x = np.asarray(x, float)
    h = half(x) if len(x) > 1 else 0.0
    return x.mean() - h, x.mean() + h


def long_table(levels, st, methods, key='success'):
    """one row per (method, level, seed)"""
    rows = []
    for m in methods:
        for x, e in levels:
            for v in S3.get(e, st, m, key):
                rows.append((NAME[m], x, float(v)))
    return pd.DataFrame(rows, columns=['Method', 'x', 'y'])


def line_methods(ax, df, methods, band_for=('mappo-pah', 'fixed-weight-mappo')):
    for m in methods:                                            # the proposed method is drawn last, on top
        d = df[df.Method == NAME[m]]
        pah = m == 'mappo-pah'
        sns.lineplot(data=d, x='x', y='y', ax=ax, color=STYLE[m][0], marker=STYLE[m][1], linestyle=STYLE[m][2],
                     linewidth=1.6 if pah else 1.1, markersize=4.8 if pah else 4.2, markeredgecolor='white',
                     markeredgewidth=0.5, errorbar=tci if m in band_for else None,
                     err_kws=dict(alpha=0.13, linewidth=0), zorder=4 if pah else 3, legend=False)


def methods_legend(fig, methods, ncol=3):
    fig.legend(handles=V4.handles(methods), loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=ncol, frameon=False)


# ------------------------------------------------------------------------------------------------ seaborn figures
def fig_main():
    fig, axs = plt.subplots(1, 2, figsize=(TW, 3.2), sharey=True, gridspec_kw={'wspace': 0.06})
    order = [NAME[m] for m in ORDER[::-1]]                       # seaborn puts the first category on top
    for ax, st, letter, txt in [(axs[0], 2, 'a', 'Stage 2: 5 drones, 10 discs'),
                                (axs[1], 3, 'b', 'Stage 3: 8 drones, 20 discs')]:
        df = pd.DataFrame([(NAME[m], float(v)) for m in ORDER for v in ev(st, m)], columns=['Method', 'Success'])
        sns.stripplot(data=df, x='Success', y='Method', order=order, hue='Method', hue_order=order, palette=PAL,
                      size=2.4, alpha=0.4, jitter=0.16, linewidth=0, legend=False, ax=ax, zorder=2)
        sns.pointplot(data=df, x='Success', y='Method', order=order, hue='Method', hue_order=order, palette=PAL,
                      linestyle='none', markers=[MARK[n] for n in order], markersize=3.8, errorbar=tci, capsize=0.2,
                      err_kws=dict(linewidth=1.0), legend=False, ax=ax, zorder=4)
        for i, m in enumerate(ORDER[::-1]):
            ax.text(111, i, fmt(ev(st, m).mean(), False), va='center', ha='right', fontsize=7.5,
                    fontweight='bold' if m == 'mappo-pah' else 'normal')
        ax.axvline(100.5, color=INK, lw=0.4)
        ax.set_xlim(0, 112); ax.set_xticks(range(0, 101, 20)); ax.set_xlabel('Mission success (%)')
        ax.set_ylabel(''); ax.grid(axis='y', visible=False); panel(ax, letter, txt)
    V4.bold_label(axs[0])
    axs[0].set_ylim(len(ORDER) - 0.4, -0.6)
    save(fig, 'main_success')


def fig_density():
    fig, axs = plt.subplots(1, 2, figsize=(TW, 3.0), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter, txt in [(axs[0], 2, 'a', 'Stage 2 models (5 drones)'), (axs[1], 3, 'b', 'Stage 3 models (8 drones)')]:
        lev = S3.DENSITY[st]
        line_methods(ax, long_table(lev, st, ALL), V4.ALL[::-1])
        V4.trained_mark(ax, S3.TRAINED_OBST[st])
        ax.set_xticks([n for n, _ in lev]); ax.set_xlim(8, 52); ax.set_ylim(0, 100)
        ax.set_xlabel('Obstacle discs in the test world'); ax.set_ylabel(''); panel(ax, letter, txt)
    axs[0].set_ylabel('Mission success (%)')
    methods_legend(fig, ALL)
    save(fig, 'density')


def fig_swarm(key, name, ylabel, ylim, methods):
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.95), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter, txt in [(axs[0], 2, 'a', 'Stage 2 models (trained with 5 drones)'),
                                (axs[1], 3, 'b', 'Stage 3 models (trained with 8 drones)')]:
        lev = S3.SWARM[st]
        line_methods(ax, long_table(lev, st, methods, key), methods[::-1])
        V4.trained_mark(ax, S3.TRAINED_N[st])
        ax.set_xticks([n for n, _ in lev]); ax.set_xlim(2.6, 10.4); ax.set_ylim(*ylim)
        ax.set_xlabel('Drones in the test world'); ax.set_ylabel(''); panel(ax, letter, txt)
    axs[0].set_ylabel(ylabel)
    methods_legend(fig, methods)
    save(fig, name)


def fig_noise():
    fig, ax = plt.subplots(figsize=(4.3, 2.9))
    lev = S3.NOISE
    line_methods(ax, long_table(lev, 3, ALL), ALL[::-1])
    ax.set_xticks([s for s, _ in lev]); ax.set_xticklabels(['0\n(trained)', '0.02', '0.05', '0.10'])
    ax.set_xlim(-0.005, 0.105); ax.set_ylim(0, 100)
    ax.set_xlabel(r'Sensor noise, standard deviation $\sigma$ (fraction of range)'); ax.set_ylabel('Mission success (%)')
    ax.legend(handles=V4.handles(ALL), loc='center left', bbox_to_anchor=(1.02, 0.5), frameon=False)
    save(fig, 'noise')


def fig_timing():
    fig, ax = plt.subplots(figsize=(4.3, 2.5))
    lev = S3.TIMING
    ms = S3.TIMING_METHODS
    line_methods(ax, long_table(lev, 3, ms, 'decision_ms'), ms[::-1], band_for=tuple(ms))
    ax.set_xticks([n for n, _ in lev]); ax.set_xlim(2.6, 10.4); ax.set_ylim(0, 0.32)
    ax.set_xlabel('Drones in the swarm'); ax.set_ylabel('Decision time per step (ms)')
    ax.legend(handles=V4.handles(ms), loc='center right', frameon=False)
    save(fig, 'timing')


if __name__ == '__main__':
    # figures not redrawn with seaborn: the v4 versions, drawn under the SciencePlots base style
    V4.fig_v3(); V4.fig_outcomes(); V4.fig_forest(); V4.fig_gap(); V4.fig_alpha(); V4.fig_curves(); V4.fig_rank()
    V4.dumbbell('static', ALL, 'static_targets', 'Static targets')
    V4.dumbbell('assign50', S3.E3_METHODS, 'assign_every_50', 'Assignment every 50 steps')
    V4.fig_lead()
    # seaborn figures
    fig_main(); fig_density()
    fig_swarm('success', 'swarm_success', 'Mission success (%)', (0, 100), S3.E4_METHODS)
    fig_swarm('los_per_episode', 'swarm_los', 'Loss of separation per episode', (0, 4.5), S3.E4_METHODS)
    fig_noise(); fig_timing()
    for f in ('framework.png', 'env_scene.png'):                  # diagrams are unchanged from v4
        shutil.copy(os.path.join(OUT, '..', 'figures_v4', f), os.path.join(OUT, f))
        print('  copied', f)
