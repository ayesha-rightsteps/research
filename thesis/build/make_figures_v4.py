"""
make_figures_v4.py -- the result figures of the thesis, drawn for print in one academic style.

Every figure is drawn here from the evaluation data of the repository (nothing is typed by hand except the
published numbers of the DA-MAPPO paper and the first-version tables, which are parsed from their files).
The repository is only read. Output: thesis/output/figures_v4/ (each new set of figures gets its own folder).

Style (the same for every figure):
  * drawn at the size it is printed (text width 5.8 in), so 8 to 9 pt text stays 8 to 9 pt on paper;
  * Times New Roman, thin lines, boxed axes with inward ticks, light grid, no titles inside the image
    (the Word caption is the title), panels marked (a), (b);
  * one colour and one marker per method in every figure (Okabe and Ito colour-blind-safe palette);
  * no value labels except where a figure is about the values; intervals are 95%.
Run: sandbox/venv/bin/python3 thesis/build/make_figures_v4.py

v4 = v3 with layout fixes only (same data, same numbers): legend off the lines (alpha_by_tau), key for the
markers of the forest plot, no label overlap (rank_vs_paper), grouped rows (lead_all_settings), header for the
difference column (static_targets, assign_every_50).
"""
import os, re, sys, json, glob
import importlib.util
import numpy as np
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
V4 = os.path.join(ROOT, 'sandbox', 'code', 'notebooks', 'v4')
P1B, P2 = os.path.join(V4, '02-redesign'), os.path.join(V4, '03-base-paper-baselines')
V3T = os.path.join(ROOT, 'sandbox', 'code', 'notebooks', 'v3', 'results-table', 'output')
OUT = os.path.join(ROOT, 'thesis', 'output', 'figures_v4')
os.makedirs(OUT, exist_ok=True)


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S2 = _module('summarize_p2', os.path.join(P2, 'summarize.py'))                       # final evaluation, all runs
S3 = _module('summarize_p3', os.path.join(V4, '04-base-paper-experiments', 'summarize.py'))   # Phase 3 tests

TW = 5.8                                                        # text width of the template, inches
INK, GRID = '#222222', '#E6E6E6'
plt.rcParams.update({
    'font.family': 'Times New Roman', 'mathtext.fontset': 'stix', 'font.size': 9, 'axes.labelsize': 9,
    'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5, 'legend.fontsize': 8, 'axes.linewidth': 0.6,
    'axes.edgecolor': INK, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK, 'ytick.color': INK,
    'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': False,
    'xtick.major.size': 3, 'ytick.major.size': 3, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
    'xtick.minor.visible': False, 'ytick.minor.visible': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.5, 'axes.axisbelow': True,
    'lines.linewidth': 1.2, 'lines.markersize': 4.5, 'legend.frameon': True, 'legend.framealpha': 1.0,
    'legend.edgecolor': '#BBBBBB', 'legend.fancybox': False, 'legend.borderpad': 0.4, 'legend.handlelength': 2.2,
    'patch.linewidth': 0.6, 'savefig.dpi': 400, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.03,
    'figure.facecolor': 'white', 'savefig.facecolor': 'white',
})

# one style per method, used in every figure
OURS = ['mappo-pah', 'fixed-weight-mappo', 'tau-rule-mappo', 'mappo-pah-no-hungarian', 'plain-mappo']
BASE = ['igat-style', 'da-mappo-2d', 'mappo', 'ippo']
NAME = {'mappo-pah': 'MAPPO + PAH', 'fixed-weight-mappo': 'Fixed-weight MAPPO',
        'tau-rule-mappo': 'Hand-coded τ-rule MAPPO', 'mappo-pah-no-hungarian': 'MAPPO + PAH (no assignment)',
        'plain-mappo': 'Plain MAPPO', 'igat-style': 'IGAT-style MAPPO', 'da-mappo-2d': 'DA-MAPPO (2D)',
        'mappo': 'MAPPO', 'ippo': 'IPPO'}
STYLE = {   # colour, marker, line style
    'mappo-pah':              ('#0072B2', 'o', '-'),
    'fixed-weight-mappo':     ('#D55E00', 's', '-'),
    'tau-rule-mappo':         ('#009E73', '^', '-'),
    'mappo-pah-no-hungarian': ('#CC79A7', 'D', '-'),
    'plain-mappo':            ('#E69F00', 'v', '-'),
    'igat-style':             ('#56B4E9', 'p', '--'),
    'da-mappo-2d':            ('#000000', 'X', '--'),
    'mappo':                  ('#777777', '<', '--'),
    'ippo':                   ('#AAAAAA', '>', '--'),
}
OUTCOME = [('Success', '#0072B2'), ('Collision with an obstacle', '#D55E00'),
           ('Collision between drones', '#E69F00'), ('Timeout', '#BBBBBB')]


def col(m):
    return STYLE[m][0]


def line(ax, x, y, m, band=None, **kw):
    c, mk, ls = STYLE[m]
    lw = 1.6 if m == 'mappo-pah' else 1.1
    if band is not None:
        ax.fill_between(x, y - band, y + band, color=c, alpha=0.13, linewidth=0, zorder=1)
    ax.plot(x, y, color=c, marker=mk, ls=ls, lw=lw, ms=4.8 if m == 'mappo-pah' else 4.2, mec='white', mew=0.5,
            label=NAME[m], zorder=4 if m == 'mappo-pah' else 3, **kw)


def handles(methods):
    return [Line2D([], [], color=col(m), marker=STYLE[m][1], ls=STYLE[m][2], lw=1.6 if m == 'mappo-pah' else 1.1,
                   ms=4.5, mec='white', mew=0.5, label=NAME[m]) for m in methods]


def panel(ax, letter, text=''):
    ax.set_title('({}) {}'.format(letter, text).strip(), loc='left', fontsize=9, pad=4)


def half(x):
    x = np.asarray(x, float)
    return stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))


def fmt(v, sign=True):
    return S2.f1(v, sign).replace('-', '−')


def bold_label(ax, text='MAPPO + PAH'):
    for t in ax.get_yticklabels():
        if t.get_text() == text:
            t.set_fontweight('bold')


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.png'))
    plt.close(fig)
    print('  wrote', name + '.png')


def get(st, m, k='success'):
    R = S2.load('eval_raw')
    v = np.array([R[(st, m, s)][k] for s in sorted(s for (a, b, s) in R if a == st and b == m)], dtype=float)
    return v * 100 if k in ('success', 'collision', 'timeout') else v


_CACHE = {}


def ev(st, m, k='success'):
    key = (st, m, k)
    if key not in _CACHE:
        _CACHE[key] = get(st, m, k)
    return _CACHE[key]


ALL = OURS + BASE
ORDER = sorted(ALL, key=lambda m: ev(3, m).mean())                 # best at the top of a horizontal plot


# ------------------------------------------------------------------------------------------------ first version
def fig_v3():
    def parse(path):
        rows = {}
        for ln in open(path):
            if ln.startswith('| ') and 'R_success' not in ln and '---' not in ln:
                c = [x.strip() for x in ln.strip().strip('|').split('|')]
                rows[c[0]] = [float(x) for x in re.findall(r'-?\d+\.\d+', c[1])]
        return rows
    r2, r3 = parse(os.path.join(V3T, 'table_stage2.md')), parse(os.path.join(V3T, 'table_stage3.md'))
    p2 = [('B4 (fixed alpha)', 'Fixed\nweight', 'fixed-weight-mappo'),
          ('H (tau-formula)', 'Hand-coded\nτ-rule', 'tau-rule-mappo'),
          ('M (PAH residual)', 'PAH (first\nversion)', 'mappo-pah')]
    p3 = [('B4 (fixed alpha)', 'Fixed\nweight', 'fixed-weight-mappo'),
          ('M (PAH residual)', 'PAH (first\nversion)', 'mappo-pah'),
          ('M, no Hungarian', 'PAH, no\nassignment', 'mappo-pah-no-hungarian')]
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.55), sharey=True, gridspec_kw={'wspace': 0.08})
    for ax, rows, parts, letter, txt, is_ci in [(axs[0], r2, p2, 'a', 'Stage 2: 5 drones, 5 point obstacles', False),
                                                (axs[1], r3, p3, 'b', 'Stage 3: 8 drones, 10 point obstacles', True)]:
        for x, (key, lab, m) in enumerate(parts):
            v = rows[key]
            err = [[v[0] - v[1]], [v[2] - v[0]]] if is_ci else [[v[1]], [v[1]]]
            ax.bar(x, v[0], 0.55, color=col(m), alpha=0.85, edgecolor=INK, linewidth=0.5, zorder=2)
            ax.errorbar(x, v[0], yerr=err, color=INK, capsize=2.5, lw=0.8, capthick=0.8, zorder=3)
            ax.text(x, (v[2] if is_ci else v[0] + v[1]) + 2, '%.1f' % v[0], ha='center', va='bottom', fontsize=8)
        ax.set_xticks(range(3)); ax.set_xticklabels([p[1] for p in parts], fontsize=8)
        ax.set_xlim(-0.6, 2.6); ax.set_ylim(0, 100); ax.grid(axis='x', visible=False)
        ax.tick_params(axis='x', top=False, length=0)
        panel(ax, letter, txt)
    axs[0].set_ylabel('Mission success (%)')
    save(fig, 'v3_first_version')


# ------------------------------------------------------------------------------------------------ main results
def fig_main():
    fig, axs = plt.subplots(1, 2, figsize=(TW, 3.2), sharey=True, gridspec_kw={'wspace': 0.06})
    y = np.arange(len(ORDER))
    rng = np.random.default_rng(0)
    for ax, st, letter, txt in [(axs[0], 2, 'a', 'Stage 2: 5 drones, 10 discs'),
                                (axs[1], 3, 'b', 'Stage 3: 8 drones, 20 discs')]:
        for i, m in enumerate(ORDER):
            v = ev(st, m)
            ax.scatter(v, i + rng.uniform(-0.16, 0.16, len(v)), s=5, color=col(m), alpha=0.35, linewidths=0, zorder=2)
            ax.errorbar(v.mean(), i, xerr=half(v), fmt=STYLE[m][1], color=col(m), mec='white', mew=0.5,
                        ms=5.5 if m == 'mappo-pah' else 4.8, capsize=2.2, lw=1.0, capthick=1.0, zorder=4)
            ax.text(111, i, fmt(v.mean(), False), va='center', ha='right', fontsize=7.5,
                    fontweight='bold' if m == 'mappo-pah' else 'normal')
        ax.axvline(100.5, color=INK, lw=0.4)
        ax.tick_params(axis='y', right=False)
        ax.set_xlim(0, 112); ax.set_xticks(range(0, 101, 20)); ax.set_ylim(-0.6, len(ORDER) - 0.4)
        ax.set_xlabel('Mission success (%)'); ax.grid(axis='y', visible=False)
        panel(ax, letter, txt)
    axs[0].set_yticks(y); axs[0].set_yticklabels([NAME[m] for m in ORDER]); bold_label(axs[0])
    save(fig, 'main_success')


def fig_outcomes():
    fig, ax = plt.subplots(figsize=(TW, 2.75))
    for i, m in enumerate(ORDER):
        n = 200 * len(ev(3, m))
        vals = (ev(3, m).mean(), ev(3, m, 'coll_drone_obstacle').sum() / n * 100,
                (ev(3, m, 'coll_drone_drone').sum() + ev(3, m, 'coll_both').sum()) / n * 100, ev(3, m, 'timeout').mean())
        left = 0
        for (lab, c), v in zip(OUTCOME, vals):
            ax.barh(i, v, 0.62, left=left, color=c, edgecolor='white', linewidth=0.6, zorder=2)
            if v >= 8:
                ax.text(left + v / 2, i, '%.0f' % v, ha='center', va='center', fontsize=7.5,
                        color='white' if c in ('#0072B2', '#D55E00') else INK)
            left += v
    ax.set_yticks(range(len(ORDER))); ax.set_yticklabels([NAME[m] for m in ORDER]); bold_label(ax)
    ax.set_xlim(0, 100); ax.set_ylim(-0.6, len(ORDER) - 0.4); ax.grid(axis='y', visible=False)
    ax.set_xlabel('Share of the Stage 3 test episodes (%)')
    ax.legend(handles=[Patch(fc=c, ec='white', label=l) for l, c in OUTCOME], loc='lower center',
              bbox_to_anchor=(0.5, 1.01), ncol=4, frameon=False, handlelength=1.2, columnspacing=1.2)
    save(fig, 'main_outcomes')


def forest(ax, rows, xlim, text_x):
    """rows: (label, d, lo, hi, primary). Filled marker = interval excludes zero, open = includes zero."""
    for i, (lab, d, lo, hi, primary) in enumerate(rows):
        settled = lo > 0 or hi < 0
        ax.plot([lo, hi], [i, i], color=INK, lw=1.0, zorder=3)
        ax.plot([lo, lo], [i - 0.15, i + 0.15], color=INK, lw=0.8, zorder=3)
        ax.plot([hi, hi], [i - 0.15, i + 0.15], color=INK, lw=0.8, zorder=3)
        ax.plot(d, i, 'D' if primary else 'o', ms=5.5 if primary else 4.5, mfc=INK if settled else 'white',
                mec=INK, mew=0.9, zorder=4)
    ax.axvline(0, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=2)
    ax.set_xlim(*xlim); ax.set_ylim(len(rows) - 0.4, -0.6); ax.grid(axis='y', visible=False)


def fig_forest():
    others = sorted([m for m in ALL if m != 'mappo-pah'],
                    key=lambda m: S2.welch(ev(3, 'mappo-pah'), ev(3, m))[0])
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.9), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter in [(axs[0], 2, 'a'), (axs[1], 3, 'b')]:
        rows = [(NAME[m],) + tuple(S2.welch(ev(st, 'mappo-pah'), ev(st, m))) + (st == 3 and m == 'fixed-weight-mappo',)
                for m in others]
        forest(ax, rows, (-8, 75), None)
        ax.set_xlabel('MAPPO + PAH minus method (points)')
        ax.set_xticks([0, 20, 40, 60])
        panel(ax, letter, 'Stage %d' % st)
    axs[0].set_yticks(range(len(others))); axs[0].set_yticklabels([NAME[m] for m in others])
    key = [Line2D([], [], marker='o', ls='', mfc=INK, mec=INK, ms=4.5, label='95% interval excludes zero'),
           Line2D([], [], marker='o', ls='', mfc='white', mec=INK, mew=0.9, ms=4.5, label='interval includes zero'),
           Line2D([], [], marker='D', ls='', mfc=INK, mec=INK, ms=5.5, label='primary comparison')]
    fig.legend(handles=key, loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False)
    save(fig, 'main_forest')


def fig_gap():
    chain = [('da-mappo-2d', 'DA-MAPPO\n(2D)'), ('plain-mappo', '+ conflict\ngraph'),
             ('fixed-weight-mappo', '+ two value\nheads'), ('mappo-pah', '+ PAH')]
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.7), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter in [(axs[0], 2, 'a'), (axs[1], 3, 'b')]:
        means = [ev(st, m).mean() for m, _ in chain]
        for i, (m, _) in enumerate(chain):
            if i == 0:
                ax.bar(0, means[0], 0.55, color='#D9D9D9', edgecolor=INK, linewidth=0.5, zorder=2)
                ax.text(0, means[0] + 2, fmt(means[0], False), ha='center', fontsize=7.5)
                continue
            d, lo, hi = S2.welch(ev(st, m), ev(st, chain[i - 1][0]))
            base = means[i - 1]
            ax.bar(i, means[i] - base, 0.55, bottom=base, color=col('mappo-pah') if m == 'mappo-pah' else '#9EC5E6',
                   edgecolor=INK, linewidth=0.5, zorder=2)
            ax.plot([i - 1 + 0.275, i - 0.275], [base, base], color=INK, lw=0.5, ls=(0, (2, 1.5)), zorder=1)
            ax.text(i, means[i] + 2, '{}\n[{}, {}]'.format(fmt(d), fmt(lo), fmt(hi)), ha='center', fontsize=7,
                    linespacing=1.1)
        ax.set_xticks(range(4)); ax.set_xticklabels([c[1] for c in chain], fontsize=7.5)
        ax.tick_params(axis='x', top=False, length=0)
        ax.set_ylim(0, 105); ax.set_xlim(-0.55, 3.55); ax.grid(axis='x', visible=False)
        panel(ax, letter, 'Stage %d' % st)
    axs[0].set_ylabel('Mission success (%)')
    save(fig, 'main_gap')


def fig_alpha():
    R = [json.load(open(f)) for f in glob.glob(os.path.join(P1B, 'output', 'eval_raw', '*.json'))]
    show = ['fixed-weight-mappo', 'tau-rule-mappo', 'mappo-pah']
    xt = ['τ < 1', '1 ≤ τ < 2', '2 ≤ τ < 3', 'τ = 3']
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.5), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter in [(axs[0], 2, 'a'), (axs[1], 3, 'b')]:
        for m in show:
            b = np.array([r['alpha_tau_bins'] for r in R if r['stage'] == st and r['method'] == m], float)
            mean = np.nanmean(b, axis=0)
            hw = np.array([half(b[~np.isnan(b[:, k]), k]) for k in range(4)])
            c, mk, _ = STYLE[m]
            ax.errorbar(range(4), mean, yerr=hw, color=c, marker=mk, ls='-' if m == 'mappo-pah' else '--',
                        lw=1.6 if m == 'mappo-pah' else 1.0, ms=5, mec='white', mew=0.5, capsize=2, capthick=0.8,
                        elinewidth=0.8, label=NAME[m], zorder=4 if m == 'mappo-pah' else 3)
        ax.set_xticks(range(4)); ax.set_xticklabels(xt); ax.set_xlim(-0.3, 3.3); ax.set_ylim(0, 1)
        ax.set_xlabel(r'Hazard time $\tau$ of the state (steps)')
        panel(ax, letter, 'Stage %d' % st)
    axs[0].set_ylabel(r'Weight $\alpha$ on the mission advantage')
    fig.legend(handles=handles(show), loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False)
    save(fig, 'alpha_by_tau')


def fig_curves():
    curves = [('mappo-pah', P1B), ('fixed-weight-mappo', P1B), ('plain-mappo', P1B), ('igat-style', P2),
              ('da-mappo-2d', P2)]
    grid = np.arange(100, 8001, 100)
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.6), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter in [(axs[0], 2, 'a'), (axs[1], 3, 'b')]:
        for m, root in curves:
            ys = []
            for f in sorted(glob.glob(os.path.join(root, 'runs', 'stage%d' % st, m, 'seed-*', 'history.json'))):
                h = json.load(open(f))
                ys.append(np.interp(grid, h['episode'], np.array(h['success']) * 100))
            sm = np.array([np.convolve(y, np.ones(5) / 5, mode='valid') for y in ys])
            g = grid[4:]
            c, _, ls = STYLE[m]
            mean, hw = sm.mean(0), stats.t.ppf(0.975, len(sm) - 1) * sm.std(0, ddof=1) / np.sqrt(len(sm))
            ax.fill_between(g, mean - hw, mean + hw, color=c, alpha=0.13, linewidth=0, zorder=1)
            ax.plot(g, mean, color=c, ls=ls, lw=1.6 if m == 'mappo-pah' else 1.1, zorder=3)
        ax.set_xlim(0, 8000); ax.set_ylim(0, 100); ax.set_xticks([0, 2000, 4000, 6000, 8000])
        ax.set_xticklabels(['0', '2', '4', '6', '8'])
        ax.set_xlabel('Training episodes (thousands)')
        panel(ax, letter, 'Stage %d' % st)
    axs[0].set_ylabel('Training-time success (%)')
    fig.legend(handles=[Line2D([], [], color=col(m), ls=STYLE[m][2], lw=1.6 if m == 'mappo-pah' else 1.1,
                               label=NAME[m]) for m, _ in curves], loc='upper center', bbox_to_anchor=(0.5, 0.0),
               ncol=3, frameon=False)
    save(fig, 'learning_curves')


def fig_rank():
    paper = {'DA-MAPPO': 90, 'RMAPPO': 67, 'MAPPO': 64, 'IPPO': 53, 'NavRL': 32, 'EGO-Planner v2': 43}   # Table V, ENV-3
    same = {'DA-MAPPO': 'da-mappo-2d', 'MAPPO': 'mappo', 'IPPO': 'ippo'}
    fig, axs = plt.subplots(1, 2, figsize=(TW, 3.0), gridspec_kw={'wspace': 0.8, 'width_ratios': [1, 1]})
    left = sorted(paper, key=paper.get)
    for i, k in enumerate(left):
        c = col(same[k]) if k in same else '#D9D9D9'
        axs[0].barh(i, paper[k], 0.6, color=c, edgecolor=INK, linewidth=0.5, zorder=2)
        axs[0].text(paper[k] + 1.5, i, '%d' % paper[k], va='center', fontsize=7.5)
    axs[0].set_yticks(range(len(left))); axs[0].set_yticklabels(left)
    axs[0].set_ylim(-0.6, len(left) - 0.4)
    panel(axs[0], 'a', 'DA-MAPPO paper, ENV-3')
    for i, m in enumerate(ORDER):
        c = col(m) if m in ('mappo-pah', 'da-mappo-2d', 'mappo', 'ippo') else '#D9D9D9'
        v = ev(3, m).mean()
        axs[1].barh(i, v, 0.6, color=c, edgecolor=INK, linewidth=0.5, zorder=2)
        axs[1].text(v + 1.5, i, fmt(v, False), va='center', fontsize=7.5)
    axs[1].set_yticks(range(len(ORDER)))
    axs[1].set_yticklabels([NAME[m].replace(' (no', '\n(no').replace('Hand-coded ', 'Hand-coded\n') for m in ORDER]); bold_label(axs[1])
    axs[1].set_ylim(-0.6, len(ORDER) - 0.4)
    panel(axs[1], 'b', 'This study, Stage 3')
    for ax in axs:
        ax.set_xlim(0, 105); ax.set_xticks(range(0, 101, 25)); ax.grid(axis='y', visible=False)
        ax.set_xlabel('Mission success (%)')
    save(fig, 'rank_vs_paper')


# ------------------------------------------------------------------------------------------------ Phase 3 tests
def series(levels, st, m):
    vals = [S3.get(e, st, m) for _, e in levels]
    return np.array([v.mean() for v in vals]), np.array([half(v) for v in vals])


def trained_mark(ax, x):
    ax.axvline(x, color='#888888', lw=0.7, ls=(0, (1, 1.5)), zorder=1)
    ax.text(x, 0.985, ' trained', transform=ax.get_xaxis_transform(), fontsize=7, color='#555555', va='top',
            ha='left')


def fig_density():
    fig, axs = plt.subplots(1, 2, figsize=(TW, 3.0), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter, txt in [(axs[0], 2, 'a', 'Stage 2 models (5 drones)'), (axs[1], 3, 'b', 'Stage 3 models (8 drones)')]:
        lev = S3.DENSITY[st]
        x = np.array([n for n, _ in lev])
        for m in ALL:
            mean, hw = series(lev, st, m)
            line(ax, x, mean, m, band=hw if m in ('mappo-pah', 'fixed-weight-mappo') else None)
        trained_mark(ax, S3.TRAINED_OBST[st])
        ax.set_xticks(x); ax.set_xlim(8, 52); ax.set_ylim(0, 100); ax.set_xlabel('Obstacle discs in the test world')
        panel(ax, letter, txt)
    axs[0].set_ylabel('Mission success (%)')
    fig.legend(handles=handles(ALL), loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False)
    save(fig, 'density')


def dumbbell(exp, methods, name, label):
    fig, axs = plt.subplots(1, 2, figsize=(TW, 0.3 * len(methods) + 0.9), sharey=True, gridspec_kw={'wspace': 0.42})
    for ax, st, letter in [(axs[0], 2, 'a'), (axs[1], 3, 'b')]:
        ax.text(101, -0.95, 'Change', va='bottom', ha='left', fontsize=7.5, style='italic')
        for i, m in enumerate(methods):
            a, b = S3.get(None, st, m), S3.get(exp, st, m)
            d, lo, hi = S3.paired(b, a)
            ax.plot([a.mean(), b.mean()], [i, i], color='#999999', lw=1.0, zorder=2)
            ax.plot(a.mean(), i, 'o', ms=5, mfc='white', mec=col(m), mew=1.1, zorder=3)
            ax.plot(b.mean(), i, 'o', ms=5, mfc=col(m), mec=col(m), mew=1.1, zorder=3)
            ax.text(101, i, fmt(d) + ('' if hi < 0 or lo > 0 else ' (ns)'), va='center', ha='left', fontsize=7.5)
        ax.set_xlim(0, 100); ax.set_xticks(range(0, 101, 20)); ax.set_ylim(len(methods) - 0.4, -0.6)
        ax.grid(axis='y', visible=False); ax.set_xlabel('Mission success (%)')
        panel(ax, letter, 'Stage %d' % st)
    axs[0].set_yticks(range(len(methods))); axs[0].set_yticklabels([NAME[m] for m in methods]); bold_label(axs[0])
    fig.legend(handles=[Line2D([], [], marker='o', ls='', mfc='white', mec=INK, mew=1.1, ms=5, label='Trained setting'),
                        Line2D([], [], marker='o', ls='', mfc=INK, mec=INK, ms=5, label=label)],
               loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False)
    plt.subplots_adjust(right=0.9)
    save(fig, name)


def fig_swarm(key, name, ylabel, ylim, methods):
    fig, axs = plt.subplots(1, 2, figsize=(TW, 2.95), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, st, letter, txt in [(axs[0], 2, 'a', 'Stage 2 models (trained with 5 drones)'),
                                (axs[1], 3, 'b', 'Stage 3 models (trained with 8 drones)')]:
        lev = S3.SWARM[st]
        x = np.array([n for n, _ in lev])
        for m in methods:
            vals = [S3.get(e, st, m, key) for _, e in lev]
            mean, hw = np.array([v.mean() for v in vals]), np.array([half(v) for v in vals])
            line(ax, x, mean, m, band=hw if m in ('mappo-pah', 'fixed-weight-mappo') else None)
        trained_mark(ax, S3.TRAINED_N[st])
        ax.set_xticks(x); ax.set_xlim(2.6, 10.4); ax.set_ylim(*ylim); ax.set_xlabel('Drones in the test world')
        panel(ax, letter, txt)
    axs[0].set_ylabel(ylabel)
    fig.legend(handles=handles(methods), loc='upper center', bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False)
    save(fig, name)


def fig_noise():
    fig, ax = plt.subplots(figsize=(4.3, 2.9))
    x = np.array([s for s, _ in S3.NOISE])
    for m in ALL:
        mean, hw = series(S3.NOISE, 3, m)
        line(ax, x, mean, m, band=hw if m in ('mappo-pah', 'fixed-weight-mappo') else None)
    ax.set_xticks(x); ax.set_xticklabels(['0\n(trained)', '0.02', '0.05', '0.10'])
    ax.set_xlim(-0.005, 0.105); ax.set_ylim(0, 100)
    ax.set_xlabel(r'Sensor noise, standard deviation $\sigma$ (fraction of range)')
    ax.set_ylabel('Mission success (%)')
    ax.legend(handles=handles(ALL), loc='center left', bbox_to_anchor=(1.02, 0.5), frameon=False)
    save(fig, 'noise')


def fig_timing():
    fig, ax = plt.subplots(figsize=(4.3, 2.5))
    x = np.array([n for n, _ in S3.TIMING])
    for m in S3.TIMING_METHODS:
        vals = [S3.get(e, 3, m, 'decision_ms') for _, e in S3.TIMING]
        line(ax, x, np.array([v.mean() for v in vals]), m, band=np.array([half(v) for v in vals]))
    ax.set_xticks(x); ax.set_xlim(2.6, 10.4); ax.set_ylim(0, 0.32)
    ax.set_xlabel('Drones in the swarm'); ax.set_ylabel('Decision time per step (ms)')
    ax.legend(handles=handles(S3.TIMING_METHODS), loc='center right')
    save(fig, 'timing')


def fig_lead():
    """Lead of MAPPO + PAH over Fixed-weight MAPPO in every test setting, rows grouped by kind of test."""
    def groups(st):
        g = [[('Trained setting', None)]]
        g.append([('%d discs' % n, e) for n, e in S3.DENSITY[st] if e])
        g.append([('Static targets', 'static'), ('Assignment every 50 steps', 'assign50')])
        g.append([('%d drones' % n, e) for n, e in S3.SWARM[st] if e])
        if st == 3:
            g.append([(r'Sensor noise $\sigma$ = %.2f' % sg, e) for sg, e in S3.NOISE if e])
        return [[(lab,) + tuple(S2.welch(S3.get(e, st, 'mappo-pah'), S3.get(e, st, 'fixed-weight-mappo')))
                 for lab, e in grp] for grp in g]
    fig, axs = plt.subplots(1, 2, figsize=(TW, 4.6), gridspec_kw={'wspace': 0.95})
    for ax, letter, st in [(axs[0], 'a', 2), (axs[1], 'b', 3)]:
        y, ys, labs, seps = 0.0, [], [], []
        for k, grp in enumerate(groups(st)):
            if k:
                seps.append(y - 0.15); y += 0.35
            for lab, d, lo, hi in grp:
                ax.plot([lo, hi], [y, y], color=INK, lw=1.0, zorder=3)
                for e in (lo, hi):
                    ax.plot([e, e], [y - 0.15, y + 0.15], color=INK, lw=0.8, zorder=3)
                ax.plot(d, y, 'o', ms=4.5, mfc=INK if lo > 0 or hi < 0 else 'white', mec=INK, mew=0.9, zorder=4)
                ys.append(y); labs.append(lab); y += 1
        for sy in seps:
            ax.axhline(sy, color='#BBBBBB', lw=0.5, zorder=1)
        ax.axvline(0, color=INK, lw=0.7, ls=(0, (3, 2)), zorder=2)
        ax.set_xlim(-4, 30); ax.set_ylim(y - 0.5, -0.6); ax.grid(axis='y', visible=False)
        ax.set_yticks(ys); ax.set_yticklabels(labs, fontsize=8)
        ax.set_xticks([0, 10, 20]); ax.set_xlabel('Lead over Fixed-weight MAPPO (points)')
        panel(ax, letter, 'Stage %d' % st)
    fig.text(0.5, -0.01, 'Marker = mean lead, bar = 95% interval; all intervals exclude zero.',
             ha='center', va='top', fontsize=7.5, style='italic')
    save(fig, 'lead_all_settings')


if __name__ == '__main__':
    fig_v3(); fig_main(); fig_outcomes(); fig_forest(); fig_gap(); fig_alpha(); fig_curves(); fig_rank()
    fig_density()
    dumbbell('static', ALL, 'static_targets', 'Static targets')
    dumbbell('assign50', S3.E3_METHODS, 'assign_every_50', 'Assignment every 50 steps')
    fig_swarm('success', 'swarm_success', 'Mission success (%)', (0, 100), S3.E4_METHODS)
    fig_swarm('los_per_episode', 'swarm_los', 'Loss of separation per episode', (0, 4.5), S3.E4_METHODS)
    fig_noise(); fig_timing(); fig_lead()
